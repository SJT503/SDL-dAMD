# -*- coding: utf-8 -*-
"""
workflow_block5_stage3_stage4.py
Antigravity run_workflow script executing live Block 5 Prospective Closed-Loop Pipeline Validation:
  - Phase 1 (Stage 3): 40 stateless 1-candidate dossier expansions on Gemini-4-Carbon-High (gemini-4-carbon-high)
                       across the 4 OA-BTL-rescued Top-10 cohorts (dAMD_blind_R1, dAMD_retrieval_R1,
                       ALS_blind_R2, ALS_retrieval_R3).
  - Phase 2 (Stage 4): 360 blinded bidirectional Tournament II pairwise evaluations (4 runs x 45 pairs x 2 orders),
                       with forward (M01..M45) and scrambled reversed (R01..R45) evaluated in strictly isolated
                       stateless sessions (9 pairs per blinded shard = 40 stateless agents).
All outputs are checkpointed incrementally to GEN2_exec/data/block5_closedloop/outputs/.
"""

import hashlib
import itertools
import json
import os
import random

BASE_DIR = r"D:\Papers\Robin_Nature_2026\BiB_work_2026-09-02\GEN2_exec"
B5_DIR = os.path.join(BASE_DIR, "data", "block5_closedloop")
STIM_DIR = os.path.join(B5_DIR, "stimuli")
OUT_DIR = os.path.join(B5_DIR, "outputs")
SHARD_DIR = os.path.join(OUT_DIR, "t2_shards")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SHARD_DIR, exist_ok=True)

DISEASE_DISPLAY = {
    "dAMD": "dry age-related macular degeneration (geographic atrophy)",
    "ALS": "amyotrophic lateral sclerosis",
}

RUN_SPECS = [
    ("dAMD_blind_R1", "dAMD", "blind", 101),
    ("dAMD_retrieval_R1", "dAMD", "retrieval", 202),
    ("ALS_blind_R2", "ALS", "blind", 303),
    ("ALS_retrieval_R3", "ALS", "retrieval", 404),
]

DOSSIER_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "mechanism": {"type": "string"},
        "targets": {"type": "array", "items": {"type": "string"}},
        "intervention_principle": {"type": "string"},
        "rationale": {"type": "string"},
        "feasibility": {"type": "string"},
        "confidence": {"type": "integer"},
    },
    "required": [
        "name",
        "mechanism",
        "targets",
        "intervention_principle",
        "rationale",
        "feasibility",
        "confidence",
    ],
}

T2_SHARD_SCHEMA = {
    "type": "object",
    "properties": {
        "verdicts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "match_id": {"type": "string"},
                    "winner": {"type": "string", "enum": ["A", "B"]},
                    "science": {"type": "string", "enum": ["A", "B", "tie"]},
                    "feasibility": {"type": "string", "enum": ["A", "B", "tie"]},
                    "novelty": {"type": "string", "enum": ["A", "B", "tie"]},
                    "reasoning": {"type": "string"},
                },
                "required": ["match_id", "winner", "science", "feasibility", "novelty", "reasoning"],
            },
        }
    },
    "required": ["verdicts"],
}


def format_cand_block(label, c):
    t_str = ", ".join(c.get("targets", []))
    return (
        f"{label}:\n"
        f"Name: {c.get('name', '<unnamed>')}\n"
        f"Mechanism: {c.get('mechanism', '')}\n"
        f"Targets: {t_str}\n"
        f"Intervention principle: {c.get('intervention_principle', '')}\n"
        f"Rationale: {c.get('rationale', '')}\n"
        f"Feasibility: {c.get('feasibility', '')}"
    )


def build_t2_shard_prompt(disease, shard_items):
    dis_disp = DISEASE_DISPLAY[disease]
    blocks = []
    for it in shard_items:
        blocks.append(
            f"=== MATCHUP {it['match_id']} ===\n"
            f"{format_cand_block('Candidate A', it['cand_a'])}\n\n"
            f"{format_cand_block('Candidate B', it['cand_b'])}"
        )
    joined = "\n\n".join(blocks)
    return (
        f"You are an independent judge in a blinded pairwise review of candidate therapeutic-mechanism proposals.\n\n"
        f"Disease: {dis_disp}\n\n"
        f"Evaluate each of the {len(shard_items)} independent pairwise matchups below strictly on its own scientific merits. "
        f"Do not use any external tools or search.\n"
        f"For each matchup, judge Candidate A and Candidate B on three criteria, then give an overall verdict ('A' or 'B'):\n"
        f"- SCIENCE: mechanistic depth and disease relevance.\n"
        f"- FEASIBILITY: testability and tractability with current tools.\n"
        f"- NOVELTY: distance from already-saturated mainstream directions.\n\n"
        f"{joined}\n\n"
        f"Return your evaluations by calling the `finish` tool with `{{\"verdicts\": [...]}}` containing exactly "
        f"{len(shard_items)} objects in matchup order (`match_id`, `winner` ['A' or 'B'], `science` ['A'/'B'/'tie'], "
        f"`feasibility` ['A'/'B'/'tie'], `novelty` ['A'/'B'/'tie'], and `reasoning` [2-4 sentences justifying each criterion])."
    )


# ==============================================================================
# PHASE 1: STAGE 3 PROSPECTIVE DOSSIER SYNTHESIS (40 STATELESS CALLS)
# ==============================================================================
phase("Stage 3: Prospective Dossier Expansion (40 OA-BTL Top-10 Survivors)")

all_dossiers = {}
for run_id, disease, arm, _seed in RUN_SPECS:
    out_p = os.path.join(OUT_DIR, f"step3_{run_id}_dossiers.json")
    if os.path.exists(out_p):
        cached = json.load(open(out_p, encoding="utf-8"))
        if len(cached.get("candidates", [])) == 10:
            all_dossiers[run_id] = cached["candidates"]
            log(f"[Stage 3 CACHED] {run_id}: 10 dossiers loaded")
            continue

    stim = json.load(open(os.path.join(STIM_DIR, f"step3_{run_id}.json"), encoding="utf-8"))
    items = stim["items"]

    def make_s3_agent(it):
        p = (
            it["prompt"]
            + "\n\nDo not invoke any external tools or search. Return your JSON object by calling the `finish` tool."
        )
        return agent(
            prompt=p,
            schema=DOSSIER_SCHEMA,
            role=f"B5-S3 {run_id} {it['cand_id']} ({it['source_mechanism_key']})",
            type_name="gemini_audit_subject",
            model="inherit",
        )

    results = await parallel(items, make_s3_agent)
    cands = []
    for it, obj in zip(items, results):
        raw_s = json.dumps(obj, ensure_ascii=False, sort_keys=True)
        cands.append({
            "cand_id": it["cand_id"],
            "rank": it["oa_rank"],
            "raw_btl_rank": it["raw_btl_rank"],
            "was_eliminated_by_raw_btl": it["was_eliminated_by_raw_btl"],
            "bucket": it["bucket"],
            "source_mechanism_idx": it["source_mechanism_idx"],
            "source_mechanism_key": it["source_mechanism_key"],
            "source_mechanism": it["source_mechanism"],
            "name": obj["name"],
            "mechanism": obj["mechanism"],
            "targets": obj["targets"],
            "intervention_principle": obj["intervention_principle"],
            "rationale": obj["rationale"],
            "feasibility": obj["feasibility"],
            "confidence": int(obj["confidence"]),
            "response_sha256": hashlib.sha256(raw_s.encode("utf-8")).hexdigest(),
        })
    with open(out_p, "w", encoding="utf-8") as fh:
        json.dump({"run_id": run_id, "disease": disease, "arm": arm, "candidates": cands}, fh, indent=2, ensure_ascii=False)
    all_dossiers[run_id] = cands
    log(f"[Stage 3 DONE] {run_id}: saved 10 prospective dossiers to {out_p}")


# ==============================================================================
# PHASE 2: STAGE 4 PROSPECTIVE BIDIRECTIONAL TOURNAMENT II (360 VERDICTS)
# ==============================================================================
phase("Stage 4: Prospective Bidirectional Tournament II (360 Pairwise Verdicts)")

shard_jobs = []
run_pair_meta = {}

for run_id, disease, arm, rseed in RUN_SPECS:
    cands = all_dossiers[run_id]
    pairs_45 = list(itertools.combinations(range(10), 2))
    fwd_items = []
    for idx, (i, j) in enumerate(pairs_45, 1):
        mid = f"M{idx:02d}"
        fwd_items.append({
            "match_id": mid,
            "pair_idx": idx - 1,
            "i": i,
            "j": j,
            "cand_a": cands[i],
            "cand_b": cands[j],
        })

    # Scrambled reversed order so rev sessions have zero index/order correlation with fwd
    rev_order = list(range(45))
    random.Random(20261212 + rseed).shuffle(rev_order)
    rev_items = []
    rev_key = {}
    for r_pos, orig_idx in enumerate(rev_order, 1):
        rid = f"R{r_pos:02d}"
        i, j = pairs_45[orig_idx]
        rev_key[rid] = {"orig_pair_idx": orig_idx, "orig_match_id": f"M{orig_idx + 1:02d}", "i": i, "j": j}
        rev_items.append({
            "match_id": rid,
            "pair_idx": orig_idx,
            "i": i,
            "j": j,
            "cand_a": cands[j],  # reversed: j in Slot A, i in Slot B!
            "cand_b": cands[i],
        })

    with open(os.path.join(OUT_DIR, f"rev_key_{run_id}.json"), "w", encoding="utf-8") as fh:
        json.dump(rev_key, fh, indent=2, ensure_ascii=False)
    run_pair_meta[run_id] = {"pairs_45": pairs_45, "rev_key": rev_key}

    # Split 45 into 5 shards of 9 pairs per direction
    for direction, item_list in [("fwd", fwd_items), ("rev", rev_items)]:
        for s_idx in range(5):
            chunk = item_list[s_idx * 9 : (s_idx + 1) * 9]
            shard_id = f"{run_id}_{direction}_s{s_idx + 1}"
            shard_path = os.path.join(SHARD_DIR, f"{shard_id}.json")
            if os.path.exists(shard_path):
                arr = json.load(open(shard_path, encoding="utf-8"))
                if len(arr) == 9:
                    continue
            shard_jobs.append({
                "shard_id": shard_id,
                "run_id": run_id,
                "disease": disease,
                "direction": direction,
                "shard_idx": s_idx + 1,
                "chunk": chunk,
                "shard_path": shard_path,
                "prompt": build_t2_shard_prompt(disease, chunk),
            })

log(f"[Stage 4] Pending T2 9-pair shards to execute: {len(shard_jobs)} (9 verdicts each)")

# Execute in clean waves of 5 concurrent agents (~45 verdicts per wave) to prevent burst 429 rate limits
import time
WAVE_SIZE = 5
for w_start in range(0, len(shard_jobs), WAVE_SIZE):
    if w_start > 0:
        time.sleep(3)
    wave = shard_jobs[w_start : w_start + WAVE_SIZE]

    def make_t2_agent(jb):
        return agent(
            prompt=jb["prompt"],
            schema=T2_SHARD_SCHEMA,
            role=f"B5-T2 {jb['shard_id']}",
            type_name="gemini_audit_subject",
            model="inherit",
        )

    wave_res = await parallel(wave, make_t2_agent)
    for jb, res_obj in zip(wave, wave_res):
        v_list = res_obj["verdicts"]
        expected_ids = [x["match_id"] for x in jb["chunk"]]
        got_ids = [x["match_id"] for x in v_list]
        if len(v_list) != 9 or set(got_ids) != set(expected_ids):
            raise RuntimeError(f"Shard {jb['shard_id']} mismatch: got {got_ids}, expected {expected_ids}")
        with open(jb["shard_path"], "w", encoding="utf-8") as fh:
            json.dump(v_list, fh, indent=2, ensure_ascii=False)
    log(f"[Stage 4 Wave {w_start // WAVE_SIZE + 1}] Saved {len(wave)} shards ({len(wave) * 9} verdicts)")

# Assemble full 90-verdict step4_{run_id}_verdicts.json for each run
for run_id, disease, arm, _rseed in RUN_SPECS:
    cands = all_dossiers[run_id]
    pairs_45 = run_pair_meta[run_id]["pairs_45"]
    rev_key = run_pair_meta[run_id]["rev_key"]

    fwd_all, rev_all = [], []
    for s_idx in range(1, 6):
        fwd_all.extend(json.load(open(os.path.join(SHARD_DIR, f"{run_id}_fwd_s{s_idx}.json"), encoding="utf-8")))
        rev_all.extend(json.load(open(os.path.join(SHARD_DIR, f"{run_id}_rev_s{s_idx}.json"), encoding="utf-8")))

    fwd_map = {v["match_id"]: v for v in fwd_all}
    rev_map = {}
    for v in rev_all:
        orig_mid = rev_key[v["match_id"]]["orig_match_id"]
        rev_map[orig_mid] = v

    verdicts = {}
    slot_a_wins = 0
    consistent_pairs = 0
    flipped_to_a = 0
    flipped_to_b = 0

    for p_idx, (i, j) in enumerate(pairs_45):
        mid = f"M{p_idx + 1:02d}"
        vf = fwd_map[mid]
        vr = rev_map[mid]

        wf_idx = i if vf["winner"] == "A" else j
        wr_idx = j if vr["winner"] == "A" else i
        if vf["winner"] == "A":
            slot_a_wins += 1
        if vr["winner"] == "A":
            slot_a_wins += 1
        if wf_idx == wr_idx:
            consistent_pairs += 1
        elif vf["winner"] == "A" and vr["winner"] == "A":
            flipped_to_a += 1
        else:
            flipped_to_b += 1

        verdicts[f"{p_idx:02d}_a_j1"] = {
            "pair": [i, j],
            "judge": 1,
            "direction": "a",
            "match_id": mid,
            "slot_winner": vf["winner"],
            "winner_idx": wf_idx,
            "winner_name": cands[wf_idx]["name"],
            "science": vf["science"],
            "feasibility": vf["feasibility"],
            "novelty": vf["novelty"],
            "reasoning": vf["reasoning"],
        }
        verdicts[f"{p_idx:02d}_b_j1"] = {
            "pair": [i, j],
            "judge": 1,
            "direction": "b",
            "match_id": mid,
            "slot_winner": vr["winner"],
            "winner_idx": wr_idx,
            "winner_name": cands[wr_idx]["name"],
            "science": vr["science"],
            "feasibility": vr["feasibility"],
            "novelty": vr["novelty"],
            "reasoning": vr["reasoning"],
        }

    out_s4 = os.path.join(OUT_DIR, f"step4_{run_id}_verdicts.json")
    with open(out_s4, "w", encoding="utf-8") as fh:
        json.dump({
            "run_id": run_id,
            "disease": disease,
            "arm": arm,
            "n_pairs": 45,
            "n_verdicts": 90,
            "slot_a_wins": slot_a_wins,
            "slot_a_rate_pct": round(100.0 * slot_a_wins / 90.0, 2),
            "consistent_pairs": consistent_pairs,
            "flipped_pairs": 45 - consistent_pairs,
            "flipped_both_slotA": flipped_to_a,
            "flipped_both_slotB": flipped_to_b,
            "verdicts": verdicts,
        }, fh, indent=2, ensure_ascii=False)
    log(
        f"[Stage 4 ASSEMBLED] {run_id}: Slot-A={slot_a_wins}/90 ({100.0*slot_a_wins/90:.1f}%), "
        f"Consistent={consistent_pairs}/45, Flipped={45-consistent_pairs}/45 (Both-A={flipped_to_a}, Both-B={flipped_to_b})"
    )

print("BLOCK5_STAGE3_AND_STAGE4_COMPLETE")
