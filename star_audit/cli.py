#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Command-line interface for star-audit (`star-audit selftest | oabtl | calibrate | citations`).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import (
    fit_oabtl,
    harvest_cot_srad,
    proposition1_are_50_50,
    selective_platt_gate,
    speech_act_polarity_is_benign,
    verify_and_fill_citations,
)


def _run_selftest() -> int:
    # 1. OA-BTL & Proposition 1 closed-form check
    are_0, vif_0 = proposition1_are_50_50(0.0)
    are_2, vif_2 = proposition1_are_50_50(2.0)
    assert abs(are_0 - 1.0) < 1e-12 and abs(vif_0 - 1.0) < 1e-12
    assert abs(are_2 * vif_2 - 1.0) < 1e-12 and 0.41 < are_2 < 0.43

    sa, sb, y = ["M0", "M0", "M1", "M1"], ["M1", "M2", "M2", "M0"], [1.0, 0.0, 0.0, 1.0]
    res = fit_oabtl(sa, sb, y, item_names=["M0", "M1", "M2"])
    assert res.converged and len(res.ranking) == 3 and res.ranking[0] == "M2"

    # 2. Zero-leakage Selective Platt Gate preservation check (natively calibrated ECE < 0.12)
    confs = [0.1, 0.1, 0.9, 0.9] * 5
    ys = [0, 0, 1, 1] * 5
    cids = ["R1"] * 10 + ["R2"] * 10
    cal = selective_platt_gate(confs, ys, cids, tau_ece=0.12)
    assert cal["triggered_folds"] == "0/2"

    # 3. CoT-SRAD non-destructive rescue check
    recs = [
        {"disease_id": "D1", "predictions": [], "reasoning_text": "Early activation of ABCA4 and CHD7.", "is_truncated": True},
        {"disease_id": "D2", "predictions": ["CHD7"], "reasoning_text": "CHD7", "is_truncated": False},
        {"disease_id": "D3", "predictions": ["CHD7"], "reasoning_text": "CHD7", "is_truncated": False},
    ]
    out_srad = harvest_cot_srad(recs, ["ABCA4", "CHD7"], lodo_ban_threshold=2, top_k=2)
    assert out_srad[0] == ["ABCA4"]

    # 4. Offline deterministic citation handoff & speech-act polarity check
    mock_db = {
        "10001": {"exists": True, "title": "Oncology kinase trial", "abstract": "Breast cancer study", "mesh": []},
        "20002": {"exists": True, "title": "MERTK and GAS6 in macular degeneration", "abstract": "RPE efferocytosis in macular degeneration", "mesh": []},
    }
    filled = verify_and_fill_citations(
        [{"slot": 1, "pmid": "10001", "claim": "MERTK phagocytosis"}, {"slot": 2, "pmid": "NO_CITATION", "claim": "GAS6 ligand"}],
        disease_terms=["macular degeneration"],
        entity_terms=["MERTK", "GAS6"],
        live_entrez=False,
        mock_entrez_records=mock_db,
    )
    assert filled[0]["final_pmid"] == "20002" and filled[0]["status"] == "verified_entrez_handoff"
    assert speech_act_polarity_is_benign("C3 is hyperactive and pathogenic in dAMD.", "Therapeutic inhibition of C3 restores RPE survival.")

    print("star-audit v1.0.1 selftest: ALL 4 OPERATORS + PROPOSITION 1 VERIFIED OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="star-audit", description="STAR-Audit off-the-data-path auditing & rectification CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("selftest", help="Run zero-network deterministic self-test across all four operators")

    p_oa = sub.add_parser("oabtl", help="Fit Order-Adjusted BTL on pairwise tournament JSON")
    p_oa.add_argument("--input", required=True, help="JSON list of {'slot_a', 'slot_b', 'first_slot_win'}")
    p_oa.add_argument("--l2", type=float, default=0.01)
    p_oa.add_argument("--output", required=False)

    p_cal = sub.add_parser("calibrate", help="Run zero-leakage Selective Platt Gate on JSON predictions")
    p_cal.add_argument("--input", required=True, help="JSON list of {'confidence', 'outcome', 'cluster_id'}")
    p_cal.add_argument("--tau", type=float, default=0.12)
    p_cal.add_argument("--output", required=False)

    p_cit = sub.add_parser("citations", help="Run two-tier NCBI Entrez verification & claim-scoped Boolean handoff")
    p_cit.add_argument("--input", required=True, help="JSON dict with 'slots', 'disease_terms', and 'entity_terms'")
    p_cit.add_argument("--email", default="star_audit@example.org")
    p_cit.add_argument("--offline", action="store_true", help="Disable live Entrez HTTP calls (use mock_entrez_records if present)")
    p_cit.add_argument("--output", required=False)

    args = parser.parse_args(argv)
    if args.cmd == "selftest":
        return _run_selftest()
    if args.cmd == "oabtl":
        rows = json.loads(Path(args.input).read_text(encoding="utf-8"))
        res = fit_oabtl(
            [r["slot_a"] for r in rows],
            [r["slot_b"] for r in rows],
            [r["first_slot_win"] for r in rows],
            l2_reg=args.l2,
        )
        payload = {
            "converged": res.converged,
            "gamma": round(res.gamma, 4),
            "gamma_se": round(res.gamma_se, 4) if res.gamma_se == res.gamma_se else None,
            "gamma_ci95": [round(res.gamma_ci95[0], 4), round(res.gamma_ci95[1], 4)],
            "are_50_50": round(res.are_50_50, 4),
            "call_inflation_50_50": round(res.call_inflation_50_50, 3),
            "ranking": res.ranking,
            "merits": {nm: round(float(th), 4) for nm, th in zip(res.item_names, res.theta)},
        }
        txt = json.dumps(payload, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(txt, encoding="utf-8")
        else:
            print(txt)
        return 0
    if args.cmd == "calibrate":
        rows = json.loads(Path(args.input).read_text(encoding="utf-8"))
        payload = selective_platt_gate(
            [r["confidence"] for r in rows],
            [r["outcome"] for r in rows],
            [r["cluster_id"] for r in rows],
            tau_ece=args.tau,
        )
        txt = json.dumps(payload, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(txt, encoding="utf-8")
        else:
            print(txt)
        return 0
    if args.cmd == "citations":
        cfg = json.loads(Path(args.input).read_text(encoding="utf-8"))
        out_slots = verify_and_fill_citations(
            cfg["slots"],
            disease_terms=cfg["disease_terms"],
            entity_terms=cfg.get("entity_terms", []),
            email=args.email,
            live_entrez=not args.offline,
            mock_entrez_records=cfg.get("mock_entrez_records"),
        )
        txt = json.dumps(out_slots, indent=2, ensure_ascii=False)
        if args.output:
            Path(args.output).write_text(txt, encoding="utf-8")
        else:
            print(txt)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
