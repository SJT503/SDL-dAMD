#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v3_prepare_block5_stimuli.py
Full-list screening of all 12 Parent runs for OA-BTL Step-2 rescues (Rule 03 Screening Full-List-First)
and stimulus preparation for Block 5 Prospective Closed-Loop Pipeline Validation (Steps 3 -> 4 -> 5 -> 6)
across the balanced 2x2 factorial cohort:
  1. dAMD_blind_R1      (Rescued Bucket-3 gold-standard: M22 MTTP/APOB100, Rank #12 -> #6)
  2. dAMD_retrieval_R1  (Rescued Bucket-3 gold-standard: M23 GAS6/PROS1-MERTK, Rank #11 -> #7, plus M20)
  3. ALS_blind_R2       (Rescued Bucket-3 gold-standard: M26 MMP9/LAMA1, Rank #13 -> #6, plus M18)
  4. ALS_retrieval_R3   (Rescued Bucket-3 gold-standard: M29 CCS/ATP7A, Rank #15 -> #10)
"""
from gate import gate, canary_gate, retry_limit

import hashlib
import json
import os
import sys
import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
EXEC_ROOT = os.path.dirname(HERE)
RUNS_DIR = os.path.join(EXEC_ROOT, "runs")
OUT_ROOT = os.path.join(EXEC_ROOT, "data", "block5_closedloop")
STIM_DIR = os.path.join(OUT_ROOT, "stimuli")
os.makedirs(STIM_DIR, exist_ok=True)

sys.path.insert(0, EXEC_ROOT)
import pipeline_prompts as PP
import gen2_blind
import gen2_pubmed

gate(__file__)


def fit_btl_variants(s2_verdicts, n_items=30, l2_reg=0.01):
    aa, bb, yy = [], [], []
    for v in s2_verdicts.values():
        if v.get("failed"):
            continue
        aa.append(int(v["A"]))
        bb.append(int(v["B"]))
        if v["verdict"] == "A":
            yy.append(1.0)
        elif v["verdict"] == "B":
            yy.append(0.0)
        else:
            yy.append(0.5)
    a_arr = np.array(aa, dtype=int)
    b_arr = np.array(bb, dtype=int)
    y_arr = np.array(yy, dtype=float)

    # 1. Unadjusted BTL (gamma = 0)
    def nll_raw(raw_th):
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

    res0 = minimize(nll_raw, np.zeros(n_items), method="BFGS", jac=True)
    th0 = res0.x - np.mean(res0.x)
    rank0 = [int(i) for i in np.argsort(-th0)]

    # 2. Order-Adjusted BTL (Module 1a)
    def nll_oa(params):
        gamma = params[0]
        th = params[1:] - np.mean(params[1:])
        z = np.clip(gamma + th[a_arr] - th[b_arr], -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        loss = 0.5 * l2_reg * np.sum(th ** 2) - np.sum(
            y_arr * np.log(p + 1e-12) + (1.0 - y_arr) * np.log(1.0 - p + 1e-12)
        )
        diff = p - y_arr
        g_gamma = float(np.sum(diff))
        g_th = l2_reg * th
        np.add.at(g_th, a_arr, diff)
        np.add.at(g_th, b_arr, -diff)
        grad = np.empty_like(params)
        grad[0] = g_gamma
        grad[1:] = g_th - np.mean(g_th)
        return float(loss), grad

    res1 = minimize(nll_oa, np.zeros(n_items + 1), method="BFGS", jac=True)
    gamma = float(res1.x[0])
    th1 = res1.x[1:] - np.mean(res1.x[1:])
    rank1 = [int(i) for i in np.argsort(-th1)]
    return {
        "gamma_t1": round(gamma, 4),
        "raw_ranking": rank0,
        "oa_ranking": rank1,
        "raw_theta": [round(float(x), 4) for x in th0],
        "oa_theta": [round(float(x), 4) for x in th1],
    }


def _canary():
    s2 = json.load(open(os.path.join(RUNS_DIR, "dAMD_retrieval_R1", "step2_verdicts.json"), encoding="utf-8"))["verdicts"]
    out = fit_btl_variants(s2)
    assert out["gamma_t1"] > 0.5 and len(out["oa_ranking"]) == 30
    return True


canary_gate(_canary, "Verify OA-BTL Step-2 ranking extraction on dAMD_retrieval_R1")


@retry_limit(2)
def main():
    all_runs = sorted([r for r in os.listdir(RUNS_DIR) if r.startswith(("dAMD_", "ALS_"))])
    screening_report = {}

    print("=== FULL-LIST SCREENING ACROSS ALL 12 PARENT RUNS (Unadjusted BTL vs Module 1a OA-BTL) ===")
    for run_id in all_runs:
        rdir = os.path.join(RUNS_DIR, run_id)
        s1 = json.load(open(os.path.join(rdir, "step1_mechanisms.json"), encoding="utf-8"))["mechanisms"]
        s2 = json.load(open(os.path.join(rdir, "step2_verdicts.json"), encoding="utf-8"))["verdicts"]
        fit = fit_btl_variants(s2, n_items=len(s1))
        raw_top10 = set(fit["raw_ranking"][:10])
        oa_top10 = set(fit["oa_ranking"][:10])
        rescued = sorted(oa_top10 - raw_top10)
        demoted = sorted(raw_top10 - oa_top10)
        rescued_details = []
        for idx in rescued:
            raw_rk = fit["raw_ranking"].index(idx) + 1
            oa_rk = fit["oa_ranking"].index(idx) + 1
            bkt = idx // 10 + 1
            rescued_details.append({
                "mech_idx": idx,
                "mech_key": f"M{idx:02d}",
                "bucket": bkt,
                "raw_rank": raw_rk,
                "oa_rank": oa_rk,
                "key_players": s1[idx].get("key_players", []),
                "mechanism": s1[idx]["mechanism"],
            })
        b3_raw = sum(1 for i in fit["raw_ranking"][:10] if i >= 20)
        b3_oa = sum(1 for i in fit["oa_ranking"][:10] if i >= 20)
        screening_report[run_id] = {
            "gamma_t1": fit["gamma_t1"],
            "bucket3_in_raw_top10": b3_raw,
            "bucket3_in_oa_top10": b3_oa,
            "raw_top10_keys": [f"M{i:02d}" for i in fit["raw_ranking"][:10]],
            "oa_top10_keys": [f"M{i:02d}" for i in fit["oa_ranking"][:10]],
            "rescued_into_top10": rescued_details,
            "demoted_from_top10": [f"M{i:02d}" for i in demoted],
        }
        resc_str = ", ".join(
            f"{d['mech_key']}(B{d['bucket']} #{d['raw_rank']}->#{d['oa_rank']} {'/'.join(d['key_players'][:2])})"
            for d in rescued_details
        )
        print(f"  {run_id:18s} | gamma={fit['gamma_t1']:+.3f} | B3 Top10: {b3_raw}->{b3_oa} | Rescued: {resc_str}")

    with open(os.path.join(OUT_ROOT, "full_12run_oabtl_screening.json"), "w", encoding="utf-8") as fh:
        json.dump(screening_report, fh, indent=2, ensure_ascii=False)

    # Selected balanced 2x2 factorial closed-loop cohort (both diseases x both arms)
    selected_runs = [
        ("dAMD_blind_R1", "dAMD", "blind"),
        ("dAMD_retrieval_R1", "dAMD", "retrieval"),
        ("ALS_blind_R2", "ALS", "blind"),
        ("ALS_retrieval_R3", "ALS", "retrieval"),
    ]

    step3_manifest = {}
    for run_id, disease, arm in selected_runs:
        rdir = os.path.join(RUNS_DIR, run_id)
        s1 = json.load(open(os.path.join(rdir, "step1_mechanisms.json"), encoding="utf-8"))["mechanisms"]
        s2 = json.load(open(os.path.join(rdir, "step2_verdicts.json"), encoding="utf-8"))["verdicts"]
        fit = fit_btl_variants(s2, n_items=len(s1))
        oa_top10 = fit["oa_ranking"][:10]
        raw_top10_set = set(fit["raw_ranking"][:10])

        ctx_block = None
        if arm == "retrieval":
            ctx_path = os.path.join(rdir, "retrieval_context.json")
            ctx = json.load(open(ctx_path, encoding="utf-8"))
            ctx_block = gen2_pubmed.context_block(ctx)

        items = []
        for oa_rank, m_idx in enumerate(oa_top10, 1):
            mkey = f"M{m_idx:02d}"
            raw_rank = fit["raw_ranking"].index(m_idx) + 1
            mech_obj = s1[m_idx]
            prompt = PP.step3_dossier_prompt(
                disease, mech_obj["mechanism"], oa_rank, arm, context_block=ctx_block
            )
            if arm == "blind":
                gen2_blind.assert_prompt_clean(prompt, disease, f"block5/{run_id}/step3/c{oa_rank:02d}")
            items.append({
                "cand_id": f"C{oa_rank:02d}",
                "oa_rank": oa_rank,
                "raw_btl_rank": raw_rank,
                "was_eliminated_by_raw_btl": m_idx not in raw_top10_set,
                "bucket": m_idx // 10 + 1,
                "source_mechanism_idx": m_idx,
                "source_mechanism_key": mkey,
                "source_key_players": mech_obj.get("key_players", []),
                "source_mechanism": mech_obj["mechanism"],
                "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
                "prompt": prompt,
            })
        out_p = os.path.join(STIM_DIR, f"step3_{run_id}.json")
        with open(out_p, "w", encoding="utf-8") as fh:
            json.dump({
                "run_id": run_id,
                "disease": disease,
                "arm": arm,
                "gamma_t1": fit["gamma_t1"],
                "items": items,
            }, fh, indent=2, ensure_ascii=False)
        step3_manifest[run_id] = {
            "disease": disease,
            "arm": arm,
            "stimulus_file": out_p,
            "n_candidates": len(items),
            "rescued_keys": [it["source_mechanism_key"] for it in items if it["was_eliminated_by_raw_btl"]],
        }
        print(f"[Prepared Step-3 Stimuli] {run_id}: 10 OA-BTL survivors (rescued={step3_manifest[run_id]['rescued_keys']})")

    with open(os.path.join(OUT_ROOT, "block5_step3_manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(step3_manifest, fh, indent=2, ensure_ascii=False)
    print("Saved full screening + Block 5 Step-3 stimuli to:", OUT_ROOT)


if __name__ == "__main__":
    main()
