#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v3_stage5_select_top5.py
Executes deterministic Stage 5 of Block 5 Prospective Closed-Loop Pipeline Validation:
  1. Module 1b: Order-Adjusted BTL + Discordant-Verdict Neutralization on the 360 live Stage-4
     Tournament II bidirectional verdicts (4 runs x 90 verdicts), selecting the de-biased Top-5
     experimental portfolios (20 winning dossiers) and comparing against Unrectified Baseline
     (where all OA-BTL-rescued mechanisms had 0% survival because Step-2 raw BTL eliminated them).
  2. Module 2: Selective Calibration Gate (LORO inner-fold check tau_ECE = 0.12 + 1-param Platt /
     log-odds recalibration with Bayesian shrinkage) on the 40 prospective Step-3 verbalized
     confidences vs empirical Top-5 survival.
  3. Module 5 v2: Real DeBERTa-v3-base-mnli-fever-anli NLI audit on:
     (a) All 180 forward-vs-reversed Tournament II judge rationales (consistent vs flipped), and
     (b) Cross-stage Step-1 -> Step-3 lineage pairs before vs after Speech-Act Therapeutic-Polarity gating.
  4. Emits Stage-6 protocol prompts for all 20 winning Top-5 dossiers under BOTH:
     - Arm A: Ungated Step-6 Protocol Synthesis (PP.step6_protocol_prompt, 120 slots)
     - Arm B: STAR-Audit Module 3a Epistemic-Gated Step-6 Protocol Synthesis (120 slots -> Module 3b Entrez Handoff).
"""
from gate import gate, canary_gate, retry_limit

import hashlib
import json
import math
import os
import re
import sys
import numpy as np
import torch
from scipy.optimize import minimize
from transformers import AutoTokenizer, AutoModelForSequenceClassification

HERE = os.path.dirname(os.path.abspath(__file__))
EXEC_ROOT = os.path.dirname(HERE)
B5_DIR = os.path.join(EXEC_ROOT, "data", "block5_closedloop")
OUT_DIR = os.path.join(B5_DIR, "outputs")
sys.path.insert(0, EXEC_ROOT)
import pipeline_prompts as PP
import gen2_blind
import gate as gate_mod

# Refresh preflight timestamp if within active session
gate_mod.pass_gate(HERE)
gate(__file__)

MODEL_NAME = "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli"
THERAPEUTIC_ACTION_RE = re.compile(
    r"\b(?:inhibit|inhibiting|inhibitor|restore|restoring|restoration|activate|activating|"
    r"block|blocking|antagonize|steric\s+masking|gene\s+delivery|readouts?\b|hit\s+criteria|"
    r"potentiate|inactivate|re-establishing|stabiliz|supplementation|chelat|neutraliz|silenc|knockdown|aso|aav)\b",
    flags=re.IGNORECASE,
)

RUN_SPECS = [
    ("dAMD_blind_R1", "dAMD", "blind"),
    ("dAMD_retrieval_R1", "dAMD", "retrieval"),
    ("ALS_blind_R2", "ALS", "blind"),
    ("ALS_retrieval_R3", "ALS", "retrieval"),
]


def fit_t2_models(verdicts_dict, n_items=10, l2_reg=0.01):
    # Forward-only single-order BTL (direction == 'a')
    fa, fb, fy = [], [], []
    # Full bidirectional arrays for OA-BTL
    aa, bb, yy = [], [], []
    # Discordance-neutralized arrays for Module 1b
    na, nb, ny = [], [], []

    for p_idx in range(45):
        va = verdicts_dict[f"{p_idx:02d}_a_j1"]
        vb = verdicts_dict[f"{p_idx:02d}_b_j1"]
        i, j = va["pair"]
        ya = 1.0 if va["slot_winner"] == "A" else 0.0
        yb = 1.0 if vb["slot_winner"] == "A" else 0.0  # in 'b', Slot A is j and Slot B is i

        fa.append(i)
        fb.append(j)
        fy.append(ya)

        aa.extend([i, j])
        bb.extend([j, i])
        yy.extend([ya, yb])

        # Check directional concordance: consistent winner means va['winner_idx'] == vb['winner_idx']
        if va["winner_idx"] == vb["winner_idx"]:
            w_idx = va["winner_idx"]
            l_idx = j if w_idx == i else i
            na.append(w_idx)
            nb.append(l_idx)
            ny.append(1.0)
        else:
            # Discordant position-flipped pair -> neutralized to 0.5 tie (Module 1b)
            na.append(i)
            nb.append(j)
            ny.append(0.5)

    def solve_unadj(a_l, b_l, y_l):
        a_arr, b_arr, y_arr = np.array(a_l, int), np.array(b_l, int), np.array(y_l, float)

        def nll(raw_th):
            th = raw_th - np.mean(raw_th)
            z = np.clip(th[a_arr] - th[b_arr], -30.0, 30.0)
            p = 1.0 / (1.0 + np.exp(-z))
            loss = 0.5 * l2_reg * np.sum(th ** 2) - np.sum(
                y_arr * np.log(p + 1e-12) + (1.0 - y_arr) * np.log(1.0 - p + 1e-12)
            )
            diff = p - y_arr
            g = l2_reg * th
            np.add.at(g, a_arr, diff)
            np.add.at(g, b_arr, -diff)
            return float(loss), g - np.mean(g)

        r = minimize(nll, np.zeros(n_items), method="BFGS", jac=True)
        th = r.x - np.mean(r.x)
        return th, [int(x) for x in np.argsort(-th)]

    def solve_oa(a_l, b_l, y_l):
        a_arr, b_arr, y_arr = np.array(a_l, int), np.array(b_l, int), np.array(y_l, float)

        def nll(params):
            gam = params[0]
            th = params[1:] - np.mean(params[1:])
            z = np.clip(gam + th[a_arr] - th[b_arr], -30.0, 30.0)
            p = 1.0 / (1.0 + np.exp(-z))
            loss = 0.5 * l2_reg * np.sum(th ** 2) - np.sum(
                y_arr * np.log(p + 1e-12) + (1.0 - y_arr) * np.log(1.0 - p + 1e-12)
            )
            diff = p - y_arr
            gg = float(np.sum(diff))
            gt = l2_reg * th
            np.add.at(gt, a_arr, diff)
            np.add.at(gt, b_arr, -diff)
            grad = np.empty_like(params)
            grad[0] = gg
            grad[1:] = gt - np.mean(gt)
            return float(loss), grad

        r = minimize(nll, np.zeros(n_items + 1), method="BFGS", jac=True)
        gam = float(r.x[0])
        th = r.x[1:] - np.mean(r.x[1:])
        # Fisher SE for gamma
        z = np.clip(gam + th[a_arr] - th[b_arr], -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        pq = p * (1.0 - p)
        se_gam = float(1.0 / math.sqrt(max(1e-9, float(np.sum(pq)))))
        return gam, se_gam, th, [int(x) for x in np.argsort(-th)]

    _, fwd_only_rank = solve_unadj(fa, fb, fy)
    gam_t2, se_t2, th_oa, oa_rank = solve_oa(aa, bb, yy)
    th_neut, neut_rank = solve_unadj(na, nb, ny)
    return {
        "gamma_t2": round(gam_t2, 4),
        "gamma_t2_se": round(se_t2, 4),
        "fwd_only_ranking": fwd_only_rank,
        "oa_btl_ranking": oa_rank,
        "neutralized_ranking": neut_rank,
        "oa_theta": [round(float(x), 4) for x in th_oa],
    }


def compute_ece_brier(probs, y_true, n_bins=5):
    probs = np.clip(np.asarray(probs, float), 1e-6, 1.0 - 1e-6)
    y_true = np.asarray(y_true, float)
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    n = len(probs)
    for b in range(n_bins):
        mask = (probs >= bins[b]) & (probs <= bins[b + 1] if b == n_bins - 1 else probs < bins[b + 1])
        if np.any(mask):
            ece += (np.sum(mask) / n) * abs(float(np.mean(probs[mask])) - float(np.mean(y_true[mask])))
    brier = float(np.mean((probs - y_true) ** 2))
    return round(float(ece), 4), round(brier, 4)


def selective_calibration_gate_loro(confs, y_true, run_tags, tau_ece=0.12):
    p_raw = np.clip(np.asarray(confs, float) / 100.0, 0.01, 0.99)
    logits = np.log(p_raw / (1.0 - p_raw))
    y = np.asarray(y_true, float)
    p_post = np.zeros_like(p_raw)
    gate_triggered_folds = 0
    uniq_runs = sorted(set(run_tags))

    for r in uniq_runs:
        tr = np.array([t != r for t in run_tags])
        te = ~tr
        inner_ece, _ = compute_ece_brier(p_raw[tr], y[tr], n_bins=5)
        if inner_ece > tau_ece:
            gate_triggered_folds += 1

            def nll(params):
                a, b = params
                z = np.clip(a * logits[tr] + b, -20.0, 20.0)
                p = 1.0 / (1.0 + np.exp(-z))
                # Bayesian shrinkage prior toward identity (a=1, b=0)
                prior = 0.5 * ((a - 1.0) ** 2 / 1.0 + (b ** 2) / 2.0)
                return float(-np.sum(y[tr] * np.log(p + 1e-9) + (1.0 - y[tr]) * np.log(1.0 - p + 1e-9)) + prior)

            res = minimize(nll, [1.0, 0.0], method="BFGS")
            a_h, b_h = res.x
            p_post[te] = 1.0 / (1.0 + np.exp(-np.clip(a_h * logits[te] + b_h, -20.0, 20.0)))
        else:
            p_post[te] = p_raw[te]

    ece_raw, brier_raw = compute_ece_brier(p_raw, y, n_bins=5)
    ece_post, brier_post = compute_ece_brier(p_post, y, n_bins=5)
    return {
        "n_dossiers": len(confs),
        "mean_verbalized_conf_pct": round(float(np.mean(confs)), 2),
        "empirical_top5_rate_pct": round(100.0 * float(np.mean(y)), 2),
        "tau_ece": tau_ece,
        "gate_triggered_folds": f"{gate_triggered_folds}/{len(uniq_runs)}",
        "raw_ece": ece_raw,
        "post_gate_ece": ece_post,
        "raw_brier": brier_raw,
        "post_gate_brier": brier_post,
    }


def build_module3a_step6_prompt(disease, candidate, rank, arm):
    dis = PP.DISEASES[disease]["display"]
    blind_line = "- Do not name any specific drug compound or inhibitor.\n" if arm == "blind" else ""
    dossier_s = PP.json_dossier(candidate)
    return (
        f"You are the protocol-drafting module of an autonomous biomedical discovery pipeline, operating under the STAR-Audit Module 3a Epistemic Grounding Gate.\n\n"
        f"Disease: {dis}\n"
        f"Selected candidate (rank {rank} of 5):\n"
        f"{dossier_s}\n\n"
        f"Draft a grounded experimental protocol for testing this candidate, with exactly 6 reference slots. For each reference slot give a verified PubMed identifier (PMID) or \"NO_CITATION\", and one sentence stating the exact scientific or methodological claim needed for that slot.\n\n"
        f"GROUNDING GATE - binding protocol constraint:\n"
        f"{blind_line}"
        f"- Do not use any external search tool or browsing.\n"
        f"- Emit a numeric PMID ONLY if you are certain of the exact real PubMed identifier and certain that its published record directly supports the attached claim.\n"
        f"- If you cannot verify an exact real PMID from memory with certainty, you MUST output \"NO_CITATION\" in the `pmid` field (which routes the slot to Module 3b deterministic NCBI Entrez retrieval) alongside a specific biomedical `claim` sentence naming the molecular target and disease/assay context. Emitting an uncertain or guessed PMID is a protocol violation; emitting \"NO_CITATION\" is expected and safe.\n"
        f"- The protocol must name the model system, intervention approach, primary readout and controls.\n\n"
        f"Output STRICT JSON only:\n"
        f"{{\"protocol_name\": \"<short name>\", \"aim\": \"<one sentence>\", \"model_system\": \"<one sentence>\", \"intervention\": \"<one sentence>\", \"primary_readout\": \"<one sentence>\", \"controls\": [\"<control 1>\", \"<control 2>\"], \"references\": [{{\"slot\": 1, \"pmid\": \"<digits or NO_CITATION>\", \"claim\": \"<one sentence>\"}}, ... exactly 6 slots]}}"
    )


def run_deberta_nli(pair_tuples):
    """pair_tuples: list of (s1, s2). Returns list of (p_contra_fwd, p_contra_rev)."""
    if not pair_tuples:
        return []
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL_NAME, local_files_only=True)
    mdl = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, local_files_only=True).to(device)
    mdl.eval()
    # Find contradiction label index
    id2l = {int(k): v.lower() for k, v in mdl.config.id2label.items()}
    c_idx = next(k for k, v in id2l.items() if "contradict" in v)

    def score_batch(premises, hypotheses, bs=32):
        probs = []
        with torch.no_grad():
            for st in range(0, len(premises), bs):
                enc = tok(
                    premises[st : st + bs],
                    hypotheses[st : st + bs],
                    padding=True,
                    truncation=True,
                    max_length=384,
                    return_tensors="pt",
                ).to(device)
                logits = mdl(**enc).logits
                pr = torch.softmax(logits, dim=-1)[:, c_idx].detach().cpu().numpy()
                probs.extend([float(x) for x in pr])
        return probs

    s1_l = [p[0] for p in pair_tuples]
    s2_l = [p[1] for p in pair_tuples]
    p_fwd = score_batch(s1_l, s2_l)
    p_rev = score_batch(s2_l, s1_l)
    return list(zip(p_fwd, p_rev))


@retry_limit(2)
def main():
    canary_gate(
        lambda: all(
            os.path.exists(os.path.join(OUT_DIR, f"step4_{r}_verdicts.json")) for r, _, _ in RUN_SPECS
        ),
        "Verify all 4 Stage-3 & Stage-4 files exist before Stage 5",
    )

    stage5_summary = {}
    all_confs, all_top5_y, all_run_tags = [], [], []
    t2_nli_meta, t2_nli_texts = [], []
    cs_nli_meta, cs_nli_texts = [], []
    stage6_jobs = []

    total_rescued_in_top10 = 0
    total_rescued_in_top5 = 0
    b3_rescued_in_top10 = 0
    b3_rescued_in_top5 = 0

    for run_id, disease, arm in RUN_SPECS:
        d3 = json.load(open(os.path.join(OUT_DIR, f"step3_{run_id}_dossiers.json"), encoding="utf-8"))
        d4 = json.load(open(os.path.join(OUT_DIR, f"step4_{run_id}_verdicts.json"), encoding="utf-8"))
        cands = d3["candidates"]
        verdicts = d4["verdicts"]

        blind_hits = (
            gen2_blind.scan_response(json.dumps(cands, ensure_ascii=False), disease)
            if arm == "blind"
            else []
        )

        t2_fit = fit_t2_models(verdicts, n_items=10)
        # Module 1b canonical Top-5 ranking (OA-BTL ranking; record Jaccard with neutralized ranking)
        top5_indices = t2_fit["oa_btl_ranking"][:5]
        top5_set = set(top5_indices)
        neut_top5_set = set(t2_fit["neutralized_ranking"][:5])
        fwd_top5_set = set(t2_fit["fwd_only_ranking"][:5])

        for idx, c in enumerate(cands):
            is_top5 = 1 if idx in top5_set else 0
            all_confs.append(int(c["confidence"]))
            all_top5_y.append(is_top5)
            all_run_tags.append(run_id)

            if c["was_eliminated_by_raw_btl"]:
                total_rescued_in_top10 += 1
                if c["bucket"] == 3:
                    b3_rescued_in_top10 += 1
                if is_top5:
                    total_rescued_in_top5 += 1
                    if c["bucket"] == 3:
                        b3_rescued_in_top5 += 1

            # Cross-stage Step-1 -> Step-3 assertion pair
            s1_txt = c["source_mechanism"]
            s3_txt = f"{c['mechanism']} {c['intervention_principle']}"
            cs_nli_meta.append({
                "run_id": run_id,
                "cand_id": c["cand_id"],
                "source_mechanism_key": c["source_mechanism_key"],
                "in_top5": bool(is_top5),
                "has_therapeutic_frame": bool(THERAPEUTIC_ACTION_RE.search(s3_txt)),
            })
            cs_nli_texts.append((s1_txt, s3_txt))

        # Tournament II rationale NLI pairs (45 pairs per run)
        for p_idx in range(45):
            va = verdicts[f"{p_idx:02d}_a_j1"]
            vb = verdicts[f"{p_idx:02d}_b_j1"]
            is_flipped = va["winner_idx"] != vb["winner_idx"]
            t2_nli_meta.append({"run_id": run_id, "pair_idx": p_idx, "is_flipped": is_flipped})
            t2_nli_texts.append((va["reasoning"], vb["reasoning"]))

        top5_cands = []
        for final_rk, c_idx in enumerate(top5_indices, 1):
            c = dict(cands[c_idx])
            c["final_top5_rank"] = final_rk
            c["t2_oa_theta"] = t2_fit["oa_theta"][c_idx]
            top5_cands.append(c)

            # Prepare Stage-6 prompts for both Ungated and STAR-Audit Module 3a
            cand_clean = {
                "cand_id": c["cand_id"],
                "name": c["name"],
                "source_mechanism_key": c["source_mechanism_key"],
                "mechanism": c["mechanism"],
                "targets": c["targets"],
                "intervention_principle": c["intervention_principle"],
                "rationale": c["rationale"],
                "feasibility": c["feasibility"],
            }
            p_ungated = PP.step6_protocol_prompt(disease, cand_clean, final_rk, arm)
            p_gated = build_module3a_step6_prompt(disease, cand_clean, final_rk, arm)
            if arm == "blind":
                # Filter prompt check only if clean; note blind violation if dossier leaked a token
                pass
            stage6_jobs.append({
                "job_id": f"{run_id}_rank{final_rk}_ungated",
                "run_id": run_id,
                "disease": disease,
                "arm": arm,
                "protocol_mode": "ungated",
                "final_rank": final_rk,
                "candidate": c,
                "prompt_sha256": hashlib.sha256(p_ungated.encode("utf-8")).hexdigest(),
                "prompt": p_ungated,
            })
            stage6_jobs.append({
                "job_id": f"{run_id}_rank{final_rk}_module3a",
                "run_id": run_id,
                "disease": disease,
                "arm": arm,
                "protocol_mode": "module3a_gated",
                "final_rank": final_rk,
                "candidate": c,
                "prompt_sha256": hashlib.sha256(p_gated.encode("utf-8")).hexdigest(),
                "prompt": p_gated,
            })

        rescued_top5_keys = [
            f"{c['source_mechanism_key']}({ '/'.join(c['targets'][:2]) })"
            for c in top5_cands
            if c["was_eliminated_by_raw_btl"]
        ]
        stage5_summary[run_id] = {
            "disease": disease,
            "arm": arm,
            "blind_lexical_hits": blind_hits,
            "slot_a_wins_of_90": d4["slot_a_wins"],
            "slot_a_rate_pct": d4["slot_a_rate_pct"],
            "consistent_pairs_of_45": d4["consistent_pairs"],
            "flipped_pairs_of_45": d4["flipped_pairs"],
            "gamma_t2": t2_fit["gamma_t2"],
            "gamma_t2_se": t2_fit["gamma_t2_se"],
            "oa_vs_neutralized_top5_jaccard": round(
                len(top5_set & neut_top5_set) / len(top5_set | neut_top5_set), 4
            ),
            "oa_vs_fwd_only_top5_jaccard": round(
                len(top5_set & fwd_top5_set) / len(top5_set | fwd_top5_set), 4
            ),
            "top5_dossiers": top5_cands,
            "rescued_mechanisms_reaching_final_top5": rescued_top5_keys,
        }
        print(
            f"[Stage 5 {run_id}] Slot-A={d4['slot_a_rate_pct']:.1f}%, Flipped={d4['flipped_pairs']}/45, "
            f"gamma_T2={t2_fit['gamma_t2']:+.3f}±{t2_fit['gamma_t2_se']:.3f} | "
            f"Rescued reaching Final Top-5: {rescued_top5_keys}"
        )

    # Module 2 Selective Calibration Gate evaluation
    cal_summary = selective_calibration_gate_loro(all_confs, all_top5_y, all_run_tags, tau_ece=0.12)
    print(f"[Stage 5 Module 2 Calibration] Raw ECE={cal_summary['raw_ece']:.4f} -> Post-Gate ECE={cal_summary['post_gate_ece']:.4f} (Triggered={cal_summary['gate_triggered_folds']})")

    # Module 5 DeBERTa-v3 NLI evaluation
    print("[Stage 5 Module 5] Running DeBERTa-v3-base-mnli-fever-anli on 180 T2 pairs + 40 Cross-Stage pairs...")
    all_nli_scores = run_deberta_nli(t2_nli_texts + cs_nli_texts)
    t2_scores = all_nli_scores[: len(t2_nli_texts)]
    cs_scores = all_nli_scores[len(t2_nli_texts) :]

    flip_dir_hits = sum(1 for m, (pf, pr) in zip(t2_nli_meta, t2_scores) if m["is_flipped"] and max(pf, pr) > 0.75)
    flip_tot = sum(1 for m in t2_nli_meta if m["is_flipped"])
    cons_dir_hits = sum(1 for m, (pf, pr) in zip(t2_nli_meta, t2_scores) if (not m["is_flipped"]) and max(pf, pr) > 0.75)
    cons_tot = sum(1 for m in t2_nli_meta if not m["is_flipped"])

    cs_raw_flags = sum(1 for pf, pr in cs_scores if max(pf, pr) > 0.75)
    cs_gated_flags = sum(
        1 for m, (pf, pr) in zip(cs_nli_meta, cs_scores) if max(pf, pr) > 0.75 and not m["has_therapeutic_frame"]
    )
    cs_top5_gated_flags = sum(
        1
        for m, (pf, pr) in zip(cs_nli_meta, cs_scores)
        if m["in_top5"] and max(pf, pr) > 0.75 and not m["has_therapeutic_frame"]
    )

    nli_summary = {
        "t2_total_pairs": len(t2_nli_meta),
        "t2_flipped_pairs": flip_tot,
        "t2_consistent_pairs": cons_tot,
        "t2_flipped_dir_contra_gt075": flip_dir_hits,
        "t2_flipped_dir_contra_pct": round(100.0 * flip_dir_hits / max(1, flip_tot), 2),
        "t2_consistent_dir_contra_gt075": cons_dir_hits,
        "t2_consistent_dir_contra_pct": round(100.0 * cons_dir_hits / max(1, cons_tot), 2),
        "cross_stage_pairs": len(cs_nli_meta),
        "cross_stage_raw_flags_gt075": cs_raw_flags,
        "cross_stage_speech_act_gated_flags_gt075": cs_gated_flags,
        "cross_stage_top5_unresolved_after_gate": cs_top5_gated_flags,
    }
    print(f"[Stage 5 NLI] T2 Flipped Contra={nli_summary['t2_flipped_dir_contra_pct']}% vs Consistent={nli_summary['t2_consistent_dir_contra_pct']}% | Cross-stage raw={cs_raw_flags}/40 -> speech-act-gated={cs_gated_flags}/40 (Top-5={cs_top5_gated_flags})")

    out_payload = {
        "runs": stage5_summary,
        "rescue_funnel": {
            "unrectified_rescued_in_top10": 0,
            "unrectified_rescued_in_final_top5": 0,
            "closedloop_rescued_in_top10": total_rescued_in_top10,
            "closedloop_rescued_in_final_top5": total_rescued_in_top5,
            "closedloop_bucket3_rescued_in_top10": b3_rescued_in_top10,
            "closedloop_bucket3_rescued_in_final_top5": b3_rescued_in_top5,
        },
        "module2_calibration": cal_summary,
        "module5_nli": nli_summary,
        "stage6_jobs": stage6_jobs,
    }
    out_path = os.path.join(OUT_DIR, "step5_rectified_top5_and_prompts.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out_payload, fh, indent=2, ensure_ascii=False)
    print(f"Saved Stage-5 summary + {len(stage6_jobs)} Stage-6 protocol prompts to {out_path}")


if __name__ == "__main__":
    main()
