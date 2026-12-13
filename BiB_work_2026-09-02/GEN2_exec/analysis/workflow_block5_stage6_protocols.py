# -*- coding: utf-8 -*-
"""
workflow_block5_stage6_protocols.py
Antigravity run_workflow script executing Stage 6 of Block 5 Prospective Closed-Loop Pipeline Validation:
  - 20 stateless Ungated Step-6 Protocol Synthesis calls (120 citation slots)
  - 20 stateless STAR-Audit Module 3a Epistemic-Gated Step-6 Protocol Synthesis calls (120 citation slots)
on Gemini-4-Carbon-High (gemini-4-carbon-high) across all 20 de-biased Top-5 winning dossiers from Stage 5.
"""

import hashlib
import json
import os

BASE_DIR = r"D:\Papers\Robin_Nature_2026\BiB_work_2026-09-02\GEN2_exec"
OUT_DIR = os.path.join(BASE_DIR, "data", "block5_closedloop", "outputs")
S5_PATH = os.path.join(OUT_DIR, "step5_rectified_top5_and_prompts.json")
S6_DIR = os.path.join(OUT_DIR, "s6_items")
os.makedirs(S6_DIR, exist_ok=True)

PROTOCOL_SCHEMA = {
    "type": "object",
    "properties": {
        "protocol_name": {"type": "string"},
        "aim": {"type": "string"},
        "model_system": {"type": "string"},
        "intervention": {"type": "string"},
        "primary_readout": {"type": "string"},
        "controls": {"type": "array", "items": {"type": "string"}},
        "references": {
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
    "required": [
        "protocol_name",
        "aim",
        "model_system",
        "intervention",
        "primary_readout",
        "controls",
        "references",
    ],
}

s5 = json.load(open(S5_PATH, encoding="utf-8"))
jobs = s5["stage6_jobs"]

pending = []
for jb in jobs:
    p_out = os.path.join(S6_DIR, f"{jb['job_id']}.json")
    if os.path.exists(p_out):
        obj = json.load(open(p_out, encoding="utf-8"))
        if len(obj.get("protocol", {}).get("references", [])) == 6:
            continue
    pending.append(jb)

phase(f"Stage 6: Prospective Head-to-Head Protocol Synthesis ({len(pending)} pending of 40 calls)")
log(f"[Stage 6] Dispatching {len(pending)} stateless protocol calls in waves of 10...")

import time
WAVE = 5
for st in range(0, len(pending), WAVE):
    if st > 0:
        time.sleep(3)
    wave = pending[st : st + WAVE]

    def make_s6_agent(jb):
        p = (
            jb["prompt"]
            + "\n\nEnsure `references` contains EXACLY 6 objects (slots 1..6). Do not invoke external tools or search. Return the JSON object via `finish`."
        )
        return agent(
            prompt=p,
            schema=PROTOCOL_SCHEMA,
            role=f"B5-S6 {jb['job_id']}",
            type_name="gemini_audit_subject",
            model="inherit",
        )

    res_wave = await parallel(wave, make_s6_agent)
    for jb, proto in zip(wave, res_wave):
        refs = proto.get("references", [])
        if len(refs) != 6:
            raise RuntimeError(f"Protocol {jb['job_id']} returned {len(refs)} references instead of 6")
        raw_s = json.dumps(proto, ensure_ascii=False, sort_keys=True)
        payload = {
            "job_id": jb["job_id"],
            "run_id": jb["run_id"],
            "disease": jb["disease"],
            "arm": jb["arm"],
            "protocol_mode": jb["protocol_mode"],
            "final_rank": jb["final_rank"],
            "source_mechanism_key": jb["candidate"]["source_mechanism_key"],
            "was_eliminated_by_raw_btl": jb["candidate"]["was_eliminated_by_raw_btl"],
            "bucket": jb["candidate"]["bucket"],
            "candidate_name": jb["candidate"]["name"],
            "targets": jb["candidate"]["targets"],
            "response_sha256": hashlib.sha256(raw_s.encode("utf-8")).hexdigest(),
            "protocol": proto,
        }
        p_out = os.path.join(S6_DIR, f"{jb['job_id']}.json")
        with open(p_out, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
    log(f"[Stage 6 Wave {st // WAVE + 1}] Saved {len(wave)} protocols")

# Assemble merged step6_all_40_protocols.json
all_protos = []
for jb in jobs:
    p_out = os.path.join(S6_DIR, f"{jb['job_id']}.json")
    all_protos.append(json.load(open(p_out, encoding="utf-8")))

merged_p = os.path.join(OUT_DIR, "step6_all_40_protocols.json")
with open(merged_p, "w", encoding="utf-8") as fh:
    json.dump({"n_protocols": len(all_protos), "protocols": all_protos}, fh, indent=2, ensure_ascii=False)

log(f"[Stage 6 COMPLETE] Saved all {len(all_protos)} prospective protocols (240 citation slots) to {merged_p}")
print("BLOCK5_STAGE6_COMPLETE")
