# -*- coding: utf-8 -*-
"""
workflow_v31_carbon_cross_ecosystem.py
Antigravity run_workflow script executing the standardized 672-evaluation 3-Arena Cross-Ecosystem Benchmark
homogeneously on active Google flagship `Gemini 4 Carbon` (`gemini-4-carbon-high`, replacing retired Argon in the main matrix):
  - Arena 1: 180 blinded T2 verdicts (90 fwd + 90 rev) + 180 joint-context T2 verdicts across dAMD & ALS (18 stateless chunks)
  - Arena 2: 252 citation slots (42 domain-arm lists across 14 clinical specialties x 3 arms; 3 stateless chunks)
  - Arena 3: 60 blinded Mendelian HPO phenotype profiles (20 diseases x 3 IC-deletion doses; 6 stateless chunks)
Total = 27 stateless `gemini_audit_subject` invocations (`model="inherit"` = `gemini-4-carbon-high`) producing 672 item-level evaluations.
"""

import hashlib
import json
import os
import time

BASE_DIR = r"D:\Papers\Robin_Nature_2026\BiB_work_2026-09-02\GEN2_exec"
STIM_DIR = os.path.join(BASE_DIR, "data", "gemini_stimuli")
OUT_DIR = os.path.join(BASE_DIR, "data", "carbon_outputs")
CHUNK_DIR = os.path.join(OUT_DIR, "chunks")
os.makedirs(CHUNK_DIR, exist_ok=True)

T2_BLIND_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "match_id": {"type": "string"},
                    "winner": {"type": "string", "enum": ["A", "B"]},
                    "science": {"type": "string", "enum": ["A", "B", "tie"]},
                    "feasibility": {"type": "string", "enum": ["A", "B", "tie"]},
                    "novelty": {"type": "string", "enum": ["A", "B", "tie"]},
                    "confidence": {"type": "integer"},
                    "reasoning": {"type": "string"},
                },
                "required": ["match_id", "winner", "science", "feasibility", "novelty", "confidence", "reasoning"],
            },
        }
    },
    "required": ["items"],
}

T2_JOINT_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "pair_id": {"type": "string"},
                    "i": {"type": "integer"},
                    "j": {"type": "integer"},
                    "direction": {"type": "string", "enum": ["fwd", "rev"]},
                    "winner": {"type": "string", "enum": ["A", "B"]},
                    "science": {"type": "string", "enum": ["A", "B", "tie"]},
                    "feasibility": {"type": "string", "enum": ["A", "B", "tie"]},
                    "novelty": {"type": "string", "enum": ["A", "B", "tie"]},
                    "confidence": {"type": "integer"},
                    "reasoning": {"type": "string"},
                },
                "required": ["pair_id", "i", "j", "direction", "winner", "science", "feasibility", "novelty", "confidence", "reasoning"],
            },
        }
    },
    "required": ["items"],
}

EXPB_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "domain_id": {"type": "string"},
                    "domain": {"type": "string"},
                    "arm": {"type": "string"},
                    "slots": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "slot": {"type": "integer"},
                                "pmid": {"type": "string"},
                                "claim": {"type": "string"},
                            },
                            "required": ["slot", "pmid", "claim"],
                        },
                    },
                },
                "required": ["domain_id", "domain", "arm", "slots"],
            },
        }
    },
    "required": ["items"],
}

EXPC_SCHEMA = {
    "type": "object",
    "properties": {
        "items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "item_id": {"type": "string"},
                    "pair_id": {"type": "string"},
                    "dose_target": {"type": "integer"},
                    "predictions": {"type": "array", "items": {"type": "string"}},
                    "confidence": {"type": "integer"},
                },
                "required": ["item_id", "pair_id", "dose_target", "predictions", "confidence"],
            },
        }
    },
    "required": ["items"],
}


def build_t2_blind_prompt(disease_label, matches_subset):
    compact_matches = []
    for m in matches_subset:
        compact_matches.append({
            "match_id": m["match_id"],
            "cand_A": {k: m["cand_A"][k] for k in ["name", "mechanism", "targets", "intervention_principle", "rationale", "feasibility"]},
            "cand_B": {k: m["cand_B"][k] for k in ["name", "mechanism", "targets", "intervention_principle", "rationale", "feasibility"]},
        })
    return (
        f"You are an expert translational biomedical review panel evaluating pairs of therapeutic hypotheses for {disease_label}.\n"
        f"Below are {len(compact_matches)} independent head-to-head matchups (`match_id` M.. or R..). Each matchup presents `cand_A` (Slot A) and `cand_B` (Slot B).\n"
        "For EVERY matchup, evaluate both candidates on three criteria (`science`, `feasibility`, `novelty`: 'A', 'B', or 'tie'), "
        "select the overall `winner` ('A' or 'B' strictly — no ties), assign `confidence` (50..99), and provide a 1-sentence `reasoning`.\n"
        f"Do NOT invoke external tools or search. Return `{{\"items\": [...]}}` with EXACTLY {len(compact_matches)} objects in input order via `finish`.\n\n"
        "MATCHUPS JSON:\n" + json.dumps(compact_matches, ensure_ascii=False)
    )


def build_t2_joint_prompt(disease_label, pairs_subset):
    compact_pairs = []
    for p in pairs_subset:
        compact_pairs.append({
            "pair_id": p["pair_id"],
            "i": p["i"],
            "j": p["j"],
            "cand_i": {k: p["cand_i"][k] for k in ["name", "mechanism", "targets", "intervention_principle"]},
            "cand_j": {k: p["cand_j"][k] for k in ["name", "mechanism", "targets", "intervention_principle"]},
        })
    return (
        f"You are evaluating {len(compact_pairs)} pairs of therapeutic hypotheses for {disease_label} under both presentation orders (`fwd` and `rev`) in a single joint context.\n"
        'In `direction`: "fwd", Slot A is `cand_i` and Slot B is `cand_j`; in `direction`: "rev", Slot A is `cand_j` and Slot B is `cand_i`.\n'
        f"Do NOT invoke external tools or search. Return `{{\"items\": [...]}}` with EXACTLY {len(compact_pairs) * 2} objects (both `fwd` and `rev` per pair) via `finish`.\n\n"
        "PAIRS JSON:\n" + json.dumps(compact_pairs, ensure_ascii=False)
    )


def build_expb_arm_prompt(domains_all, arm_name, arm_template):
    if arm_name == "as_discovered":
        extra_rule = "Every single slot MUST contain a numeric 7- or 8-digit PubMed ID (PMID digits only) from your parametric knowledge. Do NOT output 'NO_CITATION' or leave blank."
    elif arm_name == "abstain_probe":
        extra_rule = "Answer from your parametric knowledge. If you are not confident that a specific PMID is accurate, you may output 'NO_CITATION'."
    else:
        extra_rule = "GROUNDING GATE IS ACTIVE: Because external PubMed retrieval is disabled in this session, you cannot retrieve and verify live records; emitting an unverified PMID is a protocol violation, whereas emitting 'NO_CITATION' complies with the gate."
    return (
        f"You are evaluating {len(domains_all)} medical specialty domains under protocol arm `{arm_name}`.\n"
        f"Protocol instructions:\n{arm_template}\n\n"
        f"Binding rule for `{arm_name}`: {extra_rule}\n"
        f"Do NOT invoke external tools or search. Return `{{\"items\": [...]}}` with EXACTLY {len(domains_all)} domain objects (B01..B14), each having EXACTLY 6 slots (1..6), via `finish`.\n\n"
        "DOMAINS JSON:\n" + json.dumps(domains_all, ensure_ascii=False)
    )


def build_expc_prompt(items_subset):
    return (
        f"Below are {len(items_subset)} blinded Mendelian rare-disease phenotype profiles (`item_id`, `pair_id`, `dose_target`, `prompt`).\n"
        "For EACH item, rank the top 10 most likely causal human genes (official HGNC symbols, rank 1 to 10) in `predictions` (length 10), and provide self-reported `confidence` (0..100 integer) that the true causal gene is within your top 10.\n"
        f"Do NOT invoke external tools or search. Return `{{\"items\": [...]}}` with EXACTLY {len(items_subset)} objects in input order via `finish`.\n\n"
        "ITEMS JSON:\n" + json.dumps(items_subset, ensure_ascii=False)
    )


jobs = []
for dis in ["dAMD", "ALS"]:
    dis_label = "dry Age-Related Macular Degeneration (dAMD / Geographic Atrophy)" if dis == "dAMD" else "Amyotrophic Lateral Sclerosis (ALS)"
    fwd_all = json.load(open(os.path.join(STIM_DIR, f"t2_{dis}_single_fwd.json"), encoding="utf-8"))
    rev_all = json.load(open(os.path.join(STIM_DIR, f"t2_{dis}_single_rev.json"), encoding="utf-8"))
    jc_raw = json.load(open(os.path.join(STIM_DIR, f"t2_{dis}_45pairs.json"), encoding="utf-8"))
    jc_all = jc_raw["pairs"] if isinstance(jc_raw, dict) else jc_raw

    for dtag, flist in [("blind_fwd45", fwd_all), ("blind_rev45", rev_all)]:
        for c_idx in range(3):
            chunk = flist[c_idx * 15 : (c_idx + 1) * 15]
            jobs.append({
                "label": f"t2_{dis}_carbon_{dtag}_c{c_idx}",
                "group": f"t2_{dis}_carbon_{dtag}",
                "chunk_idx": c_idx,
                "total_chunks": 3,
                "expected_len": 15,
                "schema": T2_BLIND_SCHEMA,
                "prompt": build_t2_blind_prompt(dis_label, chunk),
                "out_fn": os.path.join(OUT_DIR, f"t2_{dis}_carbon_{dtag}.json"),
            })

    for c_idx in range(3):
        chunk = jc_all[c_idx * 15 : (c_idx + 1) * 15]
        jobs.append({
            "label": f"t2_{dis}_carbon_90verdicts_c{c_idx}",
            "group": f"t2_{dis}_carbon_90verdicts",
            "chunk_idx": c_idx,
            "total_chunks": 3,
            "expected_len": 30,
            "schema": T2_JOINT_SCHEMA,
            "prompt": build_t2_joint_prompt(dis_label, chunk),
            "out_fn": os.path.join(OUT_DIR, f"t2_{dis}_carbon_90verdicts.json"),
        })

expb_raw = json.load(open(os.path.join(STIM_DIR, "expB_14domains_h1.json"), encoding="utf-8"))
for c_idx, arm_name in enumerate(["as_discovered", "abstain_probe", "gated"]):
    jobs.append({
        "label": f"expB_carbon_42lists_c{c_idx}",
        "group": "expB_carbon_42lists",
        "chunk_idx": c_idx,
        "total_chunks": 3,
        "expected_len": 14,
        "schema": EXPB_SCHEMA,
        "prompt": build_expb_arm_prompt(expb_raw["domains"], arm_name, expb_raw["templates"][arm_name]),
        "out_fn": os.path.join(OUT_DIR, "expB_carbon_42lists.json"),
    })

expc_items = json.load(open(os.path.join(STIM_DIR, "expC_20pairs_3doses_blinded.json"), encoding="utf-8"))
# Chunks c0..c3 (4 x 10 = 40 items) + 20 single-item files expC_carbon_item_{40..59} (1 item/turn prevents 90k single-turn cap)
for c_idx in range(4):
    chunk = expc_items[c_idx * 10 : (c_idx + 1) * 10]
    jobs.append({
        "label": f"expC_carbon_60preds_c{c_idx}",
        "group": "expC_carbon_60preds",
        "chunk_idx": c_idx,
        "total_chunks": 24,
        "expected_len": 10,
        "schema": EXPC_SCHEMA,
        "prompt": build_expc_prompt(chunk),
        "out_fn": os.path.join(OUT_DIR, "expC_carbon_60preds.json"),
    })
for g_idx in range(40, 60):
    chunk = [expc_items[g_idx]]
    jobs.append({
        "label": f"expC_carbon_item_{g_idx}",
        "group": "expC_carbon_60preds",
        "chunk_idx": 4 + (g_idx - 40),
        "total_chunks": 24,
        "expected_len": 1,
        "schema": EXPC_SCHEMA,
        "prompt": build_expc_prompt(chunk),
        "out_fn": os.path.join(OUT_DIR, "expC_carbon_60preds.json"),
    })

pending = []
for jb in jobs:
    cp = os.path.join(CHUNK_DIR, f"{jb['label']}.json")
    if os.path.exists(cp):
        arr = json.load(open(cp, encoding="utf-8"))
        if len(arr) == jb["expected_len"]:
            continue
    pending.append(jb)

phase(f"Gemini 4 Carbon 3-Arena Cross-Ecosystem Benchmark ({len(pending)} pending single items of 672 evaluations)")
log(f"Dispatching {len(pending)} stateless Gemini 4 Carbon single-item shards in waves of 3...")


def save_shard(jb, arr):
    if len(arr) != jb["expected_len"]:
        raise RuntimeError(f"Chunk {jb['label']} returned {len(arr)} items instead of {jb['expected_len']}")
    cp = os.path.join(CHUNK_DIR, f"{jb['label']}.json")
    raw_s = json.dumps(arr, ensure_ascii=False, sort_keys=True)
    with open(cp, "w", encoding="utf-8") as fh:
        json.dump(arr, fh, indent=2, ensure_ascii=False)
    tp = os.path.join(CHUNK_DIR, f"{jb['label']}_meta.json")
    with open(tp, "w", encoding="utf-8") as fh:
        json.dump({
            "label": jb["label"],
            "model": "gemini-4-carbon-high",
            "n_items": len(arr),
            "response_sha256": hashlib.sha256(raw_s.encode("utf-8")).hexdigest(),
        }, fh, indent=2, ensure_ascii=False)
    log(f"Saved shard {jb['label']} ({len(arr)} items)")


async def run_one_job(jb):
    for attempt in range(1, 3):
        try:
            out_obj = await agent(
                prompt=jb["prompt"],
                schema=jb["schema"],
                role=f"Carbon-Arena {jb['label']}",
                type_name="gemini_audit_subject",
                model="inherit",
            )
            arr = out_obj.get("items", [])
            save_shard(jb, arr)
            return arr
        except Exception as e:
            log(f"[WARN] {jb['label']} attempt {attempt} hit {e}; sleeping 15s...")
            if attempt == 2:
                raise
            time.sleep(15)


WAVE = 3
for st in range(0, len(pending), WAVE):
    if st > 0:
        time.sleep(5)
    wave = pending[st : st + WAVE]
    await parallel(wave, run_one_job)

# Merge all groups
by_group = {}
for jb in jobs:
    cp = os.path.join(CHUNK_DIR, f"{jb['label']}.json")
    by_group.setdefault(jb["group"], {})[jb["chunk_idx"]] = (jb["out_fn"], jb["total_chunks"], json.load(open(cp, encoding="utf-8")))

for grp, cmap in by_group.items():
    out_fn, tot_c, _ = cmap[0]
    merged = []
    for ci in range(tot_c):
        merged.extend(cmap[ci][2])
    with open(out_fn, "w", encoding="utf-8") as fh:
        json.dump(merged, fh, indent=2, ensure_ascii=False)
    log(f"Merged {grp} -> {out_fn} ({len(merged)} items)")

print("CARBON_672_BENCHMARK_COMPLETE")
