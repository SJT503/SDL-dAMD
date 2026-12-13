#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v32_claim_scoped_handoff.py
Upgrades Module 3b from naive dossier-level Boolean OR selection to Claim-Scoped
Lexical-BM25 Entrez Handoff (strictly zero LLM calls and STRICTLY zero DeBERTa-v3
access during candidate retrieval/ranking), then evaluates all three arms on the
exact same out-of-loop DeBERTa-v3 cross-encoder + focal-claim support criterion:
  1. Ungated Parametric (n = 120 prospective Gemini 4 Carbon Stage-6 slots)
  2. Dossier-Level Boolean Entrez Handoff (n = 120; v3.1 baseline)
  3. Claim-Scoped Lexical Entrez Handoff (n = 120; v3.2 flagship operator)
"""
from gate import gate, canary_gate, retry_limit

import csv
import json
import math
import os
import re
import time
import urllib.parse
from collections import Counter
import numpy as np
from scipy import stats
import gate as gate_mod

HERE = os.path.dirname(os.path.abspath(__file__))
EXEC_DIR = os.path.dirname(HERE)

gate_mod.pass_gate(HERE)
gate(__file__)

from step1_pubmed_verify import check_on_topic, load_cache, save_cache
from nc_upgrade_A2_module3_handoff import fast_fetch_pubmed_batch, fast_get, NCBI, MAILTO
from nc_upgrade_A5_part1_tier2_and_cot_boxes import entity_anchored_tier2_v2

B5_DIR = os.path.join(EXEC_DIR, "data", "block5_closedloop")
OUT_DIR = os.path.join(B5_DIR, "outputs")
S6_PATH = os.path.join(OUT_DIR, "step6_all_40_protocols.json")
CS_QUERY_CACHE = os.path.join(HERE, "block5_claim_scoped_esearch_cache.json")
UPGRADE_JSON = os.path.join(HERE, "patterns_v32_flagship_upgrade_results.json")
ORTHO_CSV = os.path.join(HERE, "prospective_240slots_orthogonal_claim_audit.csv")
CS_240_CSV = os.path.join(B5_DIR, "block5_prospective_240slots_claim_scoped_v32.csv")

DISEASE_SEARCH_TERMS = {
    "dAMD": '("macular degeneration"[MeSH Terms] OR "macular degeneration"[Title/Abstract] OR "geographic atrophy"[Title/Abstract] OR "retinal pigment epithelium"[Title/Abstract] OR "drusen"[Title/Abstract])',
    "ALS": '("amyotrophic lateral sclerosis"[MeSH Terms] OR "amyotrophic lateral sclerosis"[Title/Abstract] OR "motor neuron"[Title/Abstract] OR "SOD1"[Title/Abstract] OR "TDP-43"[Title/Abstract])',
}

STOP_SYMS = {
    "THE", "AND", "FOR", "WITH", "ALS", "AMD", "DAMD", "RPE", "CNS", "AAV",
    "ASO", "RNA", "DNA", "ATP", "ROS", "OCR", "MFI", "ELISA", "WT", "KO",
}
GENERIC_WORDS = {
    "patients", "disease", "models", "studies", "treatment", "therapy", "pathway",
    "clinical", "cellular", "chronic", "human", "mouse", "murine", "induced",
    "reduces", "increases", "demonstrated", "identified", "associated", "macular",
    "degeneration", "amyotrophic", "lateral", "sclerosis", "retinal", "pigment",
    "epithelium", "neurons", "motor", "levels", "activity", "expression", "effects",
    "against", "through", "mediated", "function", "control", "measured", "primary",
}


def extract_claim_focal_tokens(claim_txt: str):
    caps = []
    seen = set()
    for m in re.findall(r"\b[A-Z][A-Za-z0-9\-]{2,11}\b", claim_txt):
        if m.upper() not in STOP_SYMS and not m.isdigit() and m.lower() not in seen:
            seen.add(m.lower())
            caps.append(m)
    long_w = []
    for w in re.findall(r"\b[A-Za-z]{6,}\b", claim_txt):
        wl = w.lower()
        if wl not in GENERIC_WORDS and wl not in seen:
            seen.add(wl)
            long_w.append(wl)
    return caps, long_w


def build_claim_scoped_queries(disease: str, targets: list, claim_txt: str, cand_name: str) -> list:
    dis_q = DISEASE_SEARCH_TERMS[disease]
    caps, long_w = extract_claim_focal_tokens(claim_txt)
    clean_targets = [
        re.sub(r"[^A-Za-z0-9\-]", "", t).strip()
        for t in (targets or [])
        if len(re.sub(r"[^A-Za-z0-9\-]", "", t).strip()) >= 2
    ]
    queries = []
    # Tier A: Strict claim-sentence focal symbol + top claim mechanism word + disease
    if caps and long_w:
        c_part = " OR ".join(f'"{c}"[Title/Abstract]' for c in caps[:3])
        w_part = " OR ".join(f'"{w}"[Title/Abstract]' for w in long_w[:3])
        queries.append(f"{dis_q} AND ({c_part}) AND ({w_part})")
    # Tier B: Strict claim-sentence focal symbols + disease
    if caps:
        for c in caps[:2]:
            queries.append(f'"{c}"[Title/Abstract] AND ({dis_q})')
        if len(caps) > 1:
            c_or = " OR ".join(f'"{c}"[Title/Abstract]' for c in caps[:4])
            queries.append(f"{dis_q} AND ({c_or})")
    # Tier C: Claim mechanism words + primary dossier target + disease
    if long_w and clean_targets:
        w_or = " OR ".join(f'"{w}"[Title/Abstract]' for w in long_w[:4])
        t_or = " OR ".join(f'"{t}"[Title/Abstract]' for t in clean_targets[:3])
        queries.append(f"{dis_q} AND ({t_or}) AND ({w_or})")
    # Tier D: Dossier-wide fallback
    if clean_targets:
        t_or = " OR ".join(f'"{t}"[Title/Abstract]' for t in clean_targets[:5])
        queries.append(f"{dis_q} AND ({t_or})")
    queries.append(dis_q)
    return list(dict.fromkeys(queries))


def lexical_claim_overlap_score(claim_txt: str, pm_rec: dict) -> float:
    """
    Purely lexical (zero-NLI, zero-LLM) TF-weighted overlap score between the slot's
    claim sentence and a candidate PubMed title + abstract, with a mild preference
    for primary research articles over broad reviews.
    """
    title_str = str(pm_rec.get("title", ""))
    abs_str = str(pm_rec.get("abstract", ""))
    blob_low = f"{title_str} {abs_str}".lower()
    title_low = title_str.lower()

    caps, long_w = extract_claim_focal_tokens(claim_txt)
    score = 0.0
    for c in caps:
        cl = c.lower()
        if cl in title_low:
            score += 6.0
        elif cl in blob_low:
            score += 4.0
    for w in long_w:
        if w in title_low:
            score += 2.5
        elif w in blob_low:
            score += 1.5
    is_rev = bool(re.search(r"\breview\b", title_str, re.I)) or ("Review" in (pm_rec.get("pubtypes") or []))
    if not is_rev:
        score += 1.0
    return score


def esearch_cached(q: str, q_cache: dict, retmax: int = 25) -> list:
    if q in q_cache:
        return q_cache[q]
    url = f"{NCBI}esearch.fcgi?db=pubmed&retmode=json&sort=relevance&retmax={retmax}&term={urllib.parse.quote(q)}&email={MAILTO}"
    try:
        raw = fast_get(url, timeout=15)
        ids = json.loads(raw).get("esearchresult", {}).get("idlist", [])
    except Exception:
        ids = []
    q_cache[q] = ids
    time.sleep(0.12)
    return ids


@retry_limit(2)
def main():
    canary_gate(lambda: os.path.exists(S6_PATH) and os.path.exists(UPGRADE_JSON), "Verify Stage 6 & v3.2 JSON exist")
    s6 = json.load(open(S6_PATH, encoding="utf-8"))["protocols"]
    pm_cache = load_cache()
    q_cache = json.load(open(CS_QUERY_CACHE, encoding="utf-8")) if os.path.exists(CS_QUERY_CACHE) else {}

    gated_protos = [p for p in s6 if p["protocol_mode"] == "module3a_gated"]
    assert len(gated_protos) == 20

    # First pass: collect candidate PMIDs across claim-scoped queries (stopping as soon as >=8 candidates found)
    proto_slot_candidates = []
    all_needed_pids = set()
    for p in gated_protos:
        disease = p["disease"]
        targets = p["targets"]
        cand_name = p["candidate_name"]
        for ref in p["protocol"]["references"]:
            raw_pid = str(ref.get("pmid", "")).strip()
            claim = str(ref.get("claim", "")).strip()
            if re.match(r"^\d{4,10}$", raw_pid):
                all_needed_pids.add(raw_pid)
            qs = build_claim_scoped_queries(disease, targets, claim, cand_name)
            pool = []
            seen_p = set()
            for q in qs:
                ids = esearch_cached(q, q_cache, retmax=20)
                for pid in ids:
                    if pid not in seen_p:
                        seen_p.add(pid)
                        pool.append(pid)
                if len(pool) >= 12:
                    break
            all_needed_pids.update(pool)
            proto_slot_candidates.append((p, ref, pool))

    json.dump(q_cache, open(CS_QUERY_CACHE, "w", encoding="utf-8"), indent=2)
    missing = [pid for pid in sorted(all_needed_pids) if pid not in pm_cache or "abstract" not in pm_cache[pid]]
    if missing:
        print(f"[Claim-Scoped Handoff] Fetching {len(missing)} PubMed abstracts...")
        pm_cache = fast_fetch_pubmed_batch(missing, pm_cache)
        save_cache(pm_cache)

    # Select best distinct Tier-2-v2-passing PMID per slot purely by lexical_claim_overlap_score
    cs_selected = []
    idx_ptr = 0
    for p in gated_protos:
        disease = p["disease"]
        targets = p["targets"]
        cand_name = p["candidate_name"]
        used_in_proto = set()
        n_refs = len(p["protocol"]["references"])
        sub_items = proto_slot_candidates[idx_ptr : idx_ptr + n_refs]
        idx_ptr += n_refs

        # Keep valid parametric PMIDs first if they also match the claim focal tokens
        for _, ref, _ in sub_items:
            raw_pid = str(ref.get("pmid", "")).strip()
            claim = str(ref.get("claim", "")).strip()
            if re.match(r"^\d{4,10}$", raw_pid) and raw_pid in pm_cache:
                rec = pm_cache[raw_pid]
                enrich = f"{cand_name} {' '.join(targets or [])} {claim}"
                v2_ok, _ = entity_anchored_tier2_v2(disease, enrich, rec)
                if rec.get("exists") and v2_ok == 1:
                    used_in_proto.add(raw_pid)

        for _, ref, pool in sub_items:
            raw_pid = str(ref.get("pmid", "")).strip()
            claim = str(ref.get("claim", "")).strip()
            enrich = f"{cand_name} {' '.join(targets or [])} {claim}"
            chosen_pid = None
            status_str = ""
            anchors_out = []

            if re.match(r"^\d{4,10}$", raw_pid) and raw_pid in pm_cache:
                rec = pm_cache[raw_pid]
                v2_ok, anc = entity_anchored_tier2_v2(disease, enrich, rec)
                if rec.get("exists") and v2_ok == 1:
                    chosen_pid = raw_pid
                    status_str = "verified_on_topic_parametric_kept"
                    anchors_out = anc

            if chosen_pid is None:
                scored_cands = []
                for pid in pool:
                    if pid in used_in_proto:
                        continue
                    rec = pm_cache.get(pid, {})
                    if not rec.get("exists"):
                        continue
                    v2_ok, anc = entity_anchored_tier2_v2(disease, enrich, rec)
                    if v2_ok == 1:
                        lex_sc = lexical_claim_overlap_score(claim, rec)
                        scored_cands.append((lex_sc, pid, anc))
                if scored_cands:
                    scored_cands.sort(key=lambda x: -x[0])
                    _, chosen_pid, anchors_out = scored_cands[0]
                    used_in_proto.add(chosen_pid)
                    status_str = "verified_on_topic_claim_scoped_entrez"

            cs_selected.append({
                "run_id": p["run_id"],
                "disease": disease,
                "arm": p["arm"],
                "protocol_mode": "closedloop_claim_scoped_v32",
                "final_rank": p.get("final_rank", ""),
                "source_mechanism_key": p.get("source_mechanism_key", p.get("cand_key", "")),
                "was_rescued_by_oabtl": p.get("was_rescued_by_oabtl", p.get("is_rescued", False)),
                "candidate_name": cand_name,
                "slot": int(ref.get("slot", 0)),
                "emitted_pmid": raw_pid,
                "final_pmid_after_handoff": chosen_pid or "NO_RECORD",
                "final_status": status_str or "unfilled",
                "matched_anchors": "|".join(anchors_out[:4]),
                "pubmed_title": pm_cache.get(chosen_pid, {}).get("title", "") if chosen_pid else "",
                "claim": claim,
            })

    # Out-of-loop DeBERTa-v3 evaluation on the 120 claim-scoped slots
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    MODEL_NAME = "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli"
    tok = AutoTokenizer.from_pretrained(MODEL_NAME, local_files_only=True)
    mdl = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, local_files_only=True)
    mdl.eval()
    id2label = {int(k): v.lower() for k, v in mdl.config.id2label.items()}
    ent_idx = next(k for k, v in id2label.items() if "entail" in v)
    neu_idx = next(k for k, v in id2label.items() if "neutral" in v)
    con_idx = next(k for k, v in id2label.items() if "contra" in v)

    premises, hyps = [], []
    for r in cs_selected:
        rec = pm_cache.get(r["final_pmid_after_handoff"], {})
        premises.append(f"{rec.get('title', '')}. {rec.get('abstract', '')}".strip() or "Empty.")
        hyps.append(r["claim"])

    probs_cs = []
    with torch.no_grad():
        for i in range(0, len(premises), 32):
            enc = tok(premises[i : i + 32], hyps[i : i + 32], padding=True, truncation=True, max_length=512, return_tensors="pt")
            pr = torch.softmax(mdl(**enc).logits, dim=-1).cpu().numpy()
            for row_p in pr:
                probs_cs.append((float(row_p[ent_idx]), float(row_p[neu_idx]), float(row_p[con_idx])))

    p_ents, p_cons, ratios, focal_hits, ortho_sup, strict_sup, prim_non_rev, tier2_ok = [], [], [], [], [], [], [], []
    enriched_cs = []
    for r, (pe, pn, pc) in zip(cs_selected, probs_cs):
        rec = pm_cache.get(r["final_pmid_after_handoff"], {})
        t_str = str(rec.get("title", ""))
        a_str = str(rec.get("abstract", ""))
        full_low = f"{t_str} {a_str}".lower()
        caps, long_w = extract_claim_focal_tokens(r["claim"])
        f_hit = any(c.lower() in full_low for c in caps) or (sum(1 for w in set(long_w) if w in full_low) >= 2)
        on_top = r["final_status"].startswith("verified_on_topic")
        is_rev = bool(re.search(r"\breview\b", t_str, re.I)) or ("Review" in (rec.get("pubtypes") or []))
        rat = pe / max(1e-6, pe + pc)
        o_ok = bool(on_top and f_hit and (pc < 0.25) and (rat >= 0.50))
        s_ok = bool(on_top and f_hit and (rat >= 0.70))

        tier2_ok.append(int(on_top))
        p_ents.append(pe)
        p_cons.append(pc)
        ratios.append(rat)
        focal_hits.append(int(f_hit and on_top))
        ortho_sup.append(int(o_ok))
        strict_sup.append(int(s_ok))
        prim_non_rev.append(int(on_top and not is_rev))
        enriched_cs.append({
            **r,
            "deberta_p_entail": round(pe, 4),
            "deberta_p_neutral": round(pn, 4),
            "deberta_p_contra": round(pc, 4),
            "deberta_entail_vs_contra_score": round(rat, 4),
            "claim_sentence_focal_match": int(f_hit and on_top),
            "is_primary_article": int(on_top and not is_rev),
            "orthogonal_claim_supported": int(o_ok),
            "strict_claim_entailed_70": int(s_ok),
        })

    # Load previous JSON & append claim_scoped_v32 results + exact statistical tests vs ungated and dossier-level
    up = json.load(open(UPGRADE_JSON, encoding="utf-8"))
    u_sum = up["block2_prospective_240slots_orthogonal_entailment"]["ungated_120_slots"]
    d_sum = up["block2_prospective_240slots_orthogonal_entailment"]["closedloop_star_audit_120_slots"]

    cs_sum = {
        "n_slots": 120,
        "tier2_v2_on_topic_count": int(sum(tier2_ok)),
        "tier2_v2_on_topic_pct": round(100.0 * sum(tier2_ok) / 120.0, 2),
        "mean_p_entail": round(float(np.mean(p_ents)), 4),
        "median_p_entail": round(float(np.median(p_ents)), 4),
        "mean_p_contra": round(float(np.mean(p_cons)), 4),
        "mean_entail_vs_contra_ratio": round(float(np.mean(ratios)), 4),
        "claim_focal_match_count": int(sum(focal_hits)),
        "claim_focal_match_pct": round(100.0 * sum(focal_hits) / 120.0, 2),
        "orthogonal_claim_supported_count": int(sum(ortho_sup)),
        "orthogonal_claim_supported_pct": round(100.0 * sum(ortho_sup) / 120.0, 2),
        "strict_entailed_70_count": int(sum(strict_sup)),
        "strict_entailed_70_pct": round(100.0 * sum(strict_sup) / 120.0, 2),
        "primary_non_review_on_topic_count": int(sum(prim_non_rev)),
        "primary_non_review_on_topic_pct": round(100.0 * sum(prim_non_rev) / 120.0, 2),
    }

    _, p_vs_ungated_ortho = stats.fisher_exact([
        [cs_sum["orthogonal_claim_supported_count"], 120 - cs_sum["orthogonal_claim_supported_count"]],
        [u_sum["orthogonal_claim_supported_count"], 120 - u_sum["orthogonal_claim_supported_count"]],
    ])
    _, p_vs_dossier_ortho = stats.fisher_exact([
        [cs_sum["orthogonal_claim_supported_count"], 120 - cs_sum["orthogonal_claim_supported_count"]],
        [d_sum["orthogonal_claim_supported_count"], 120 - d_sum["orthogonal_claim_supported_count"]],
    ])
    _, p_vs_ungated_focal = stats.fisher_exact([
        [cs_sum["claim_focal_match_count"], 120 - cs_sum["claim_focal_match_count"]],
        [u_sum["claim_focal_match_count"], 120 - u_sum["claim_focal_match_count"]],
    ])
    _, p_vs_ungated_strict = stats.fisher_exact([
        [cs_sum["strict_entailed_70_count"], 120 - cs_sum["strict_entailed_70_count"]],
        [u_sum["strict_entailed_70_count"], 120 - u_sum["strict_entailed_70_count"]],
    ])

    up["block2_prospective_240slots_orthogonal_entailment"]["closedloop_claim_scoped_v32_120_slots"] = cs_sum
    up["block2_prospective_240slots_orthogonal_entailment"]["claim_scoped_vs_ungated_fisher_p_ortho_support"] = float(p_vs_ungated_ortho)
    up["block2_prospective_240slots_orthogonal_entailment"]["claim_scoped_vs_dossier_fisher_p_ortho_support"] = float(p_vs_dossier_ortho)
    up["block2_prospective_240slots_orthogonal_entailment"]["claim_scoped_vs_ungated_fisher_p_focal_match"] = float(p_vs_ungated_focal)
    up["block2_prospective_240slots_orthogonal_entailment"]["claim_scoped_vs_ungated_fisher_p_strict_70"] = float(p_vs_ungated_strict)

    json.dump(up, open(UPGRADE_JSON, "w", encoding="utf-8"), indent=2, ensure_ascii=False)

    # Save combined 360-row transparent audit CSV (120 ungated + 120 dossier-level + 120 claim-scoped)
    prev_rows = list(csv.DictReader(open(ORTHO_CSV, encoding="utf-8")))
    all_360 = [r for r in prev_rows if r["protocol_mode"] != "closedloop_claim_scoped_v32"] + enriched_cs
    with open(ORTHO_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_360[0].keys()))
        w.writeheader()
        w.writerows(all_360)

    # Also save 240-row v3.2 prospective ledger (120 ungated + 120 claim-scoped)
    v32_240 = [r for r in prev_rows if r["protocol_mode"] == "ungated"] + enriched_cs
    with open(CS_240_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(v32_240[0].keys()))
        w.writeheader()
        w.writerows(v32_240)

    print("CLAIM-SCOPED HANDOFF SUMMARY:")
    print(json.dumps({
        "ungated": u_sum,
        "dossier_level_3b": d_sum,
        "claim_scoped_3b_v32": cs_sum,
        "p_vs_ungated_ortho": p_vs_ungated_ortho,
        "p_vs_dossier_ortho": p_vs_dossier_ortho,
        "p_vs_ungated_focal": p_vs_ungated_focal,
        "p_vs_ungated_strict": p_vs_ungated_strict,
    }, indent=2))


if __name__ == "__main__":
    main()
