#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit test suite for the installable star_audit Python SDK & CLI."""
import math
import os
import sys
import unittest
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from gate import gate, canary_gate, retry_limit
    import gate as gate_mod
    gate_mod.pass_gate(HERE)
    gate(__file__)
except ImportError:
    def gate(*_args, **_kwargs):
        return None

    def canary_gate(fn, _desc=""):
        return fn()

    def retry_limit(_n=2):
        def _decorator(func):
            return func
        return _decorator

from star_audit import (
    build_claim_scoped_queries,
    extract_claim_focal_tokens,
    fit_oabtl,
    harvest_cot_srad,
    neutralize_bidirectional_verdicts,
    proposition1_are_50_50,
    selective_platt_gate,
    speech_act_polarity_is_benign,
    verify_and_fill_citations,
)
from star_audit.cli import main as cli_main


class TestStarAuditSDK(unittest.TestCase):
    def test_proposition1_closed_form(self):
        are0, vif0 = proposition1_are_50_50(0.0)
        self.assertAlmostEqual(are0, 1.0, places=10)
        self.assertAlmostEqual(vif0, 1.0, places=10)
        for g in [0.5, 1.0, 1.5, 2.0, 2.5]:
            are, vif = proposition1_are_50_50(g)
            self.assertAlmostEqual(are, (1.0 / math.cosh(g / 2.0)) ** 2, places=10)
            self.assertAlmostEqual(are * vif, 1.0, places=10)

    def test_oabtl_recovers_late_candidate_under_primacy(self):
        rng = np.random.default_rng(20261213)
        true_theta = np.array([-0.5, 0.0, 0.9])
        gamma_true = 1.6
        sa, sb, y = [], [], []
        for _ in range(180):
            # Strict ascending index order puts item 2 exclusively in second slot
            for i in range(3):
                for j in range(i + 1, 3):
                    p = 1.0 / (1.0 + math.exp(-(true_theta[i] - true_theta[j] + gamma_true)))
                    sa.append(f"C{i}")
                    sb.append(f"C{j}")
                    y.append(float(rng.random() < p))
        res = fit_oabtl(sa, sb, y, item_names=["C0", "C1", "C2"], l2_reg=0.01)
        self.assertTrue(res.converged)
        self.assertEqual(res.ranking[0], "C2")
        self.assertAlmostEqual(res.gamma, gamma_true, delta=0.35)

    def test_neutralize_bidirectional_flips(self):
        verdicts = [
            {"slot_a": "X", "slot_b": "Y", "first_slot_win": 1.0, "persona": "SCIENCE"},
            {"slot_a": "Y", "slot_b": "X", "first_slot_win": 1.0, "persona": "SCIENCE"},
        ]
        res = neutralize_bidirectional_verdicts(verdicts)
        self.assertAlmostEqual(float(res.theta[0]), float(res.theta[1]), places=5)

        # Unanimous bidirectional winner A > B must rank A first (no gamma collapse!)
        unanimous = [
            {"slot_a": "A", "slot_b": "B", "first_slot_win": 1.0, "judge_id": "J1"},
            {"slot_a": "B", "slot_b": "A", "first_slot_win": 0.0, "judge_id": "J1"},
            {"slot_a": "A", "slot_b": "C", "first_slot_win": 1.0, "judge_id": "J1"},
            {"slot_a": "C", "slot_b": "A", "first_slot_win": 0.0, "judge_id": "J1"},
        ]
        res_u = neutralize_bidirectional_verdicts(unanimous)
        self.assertEqual(res_u.ranking[0], "A")

    def test_edge_cases_separation_and_guards(self):
        # Complete separation on unpenalized gamma must flag converged=False
        sep = fit_oabtl(["A", "B"], ["B", "A"], [1.0, 1.0])
        self.assertFalse(sep.converged)
        with self.assertRaises(ValueError):
            fit_oabtl(["A"], ["A"], [1.0])
        with self.assertRaises(ValueError):
            selective_platt_gate([], [], [])
        with self.assertRaises(ValueError):
            build_claim_scoped_queries([], ["MERTK"], "MERTK claim")
        # Non-destructive is_truncated=False preservation + lowercase 'orf' HGNC symbol harvesting
        recs = [
            {"disease_id": "D1", "predictions": ["FTL"], "reasoning_text": "C19orf12", "is_truncated": False},
            {"disease_id": "D2", "predictions": [], "reasoning_text": "Early C19orf12 mention", "is_truncated": True},
        ]
        out_s = harvest_cot_srad(recs, ["FTL", "C19ORF12"], lodo_ban_threshold=5, top_k=5)
        self.assertEqual(out_s[0], ["FTL"])
        self.assertEqual(out_s[1], ["C19ORF12"])

    def test_selective_platt_preserves_calibrated_and_fixes_overconfident(self):
        # Well-calibrated -> 0 folds triggered
        c_good = [0.1, 0.1, 0.9, 0.9] * 5
        y_good = [0, 0, 1, 1] * 5
        cl_good = ["F1"] * 10 + ["F2"] * 10
        r_good = selective_platt_gate(c_good, y_good, cl_good, tau_ece=0.12)
        self.assertEqual(r_good["triggered_folds"], "0/2")
        self.assertEqual(r_good["raw_ece"], r_good["gated_ece"])

        # Overconfident -> 2/2 folds triggered and ECE reduced
        c_bad = [0.92] * 20
        y_bad = [1, 0, 0, 0] * 5
        r_bad = selective_platt_gate(c_bad, y_bad, cl_good, tau_ece=0.12)
        self.assertEqual(r_bad["triggered_folds"], "2/2")
        self.assertLess(r_bad["gated_ece"], r_bad["raw_ece"])

    def test_cot_srad_and_citations_and_cli(self):
        self.assertEqual(cli_main(["selftest"]), 0)

    def test_claim_scoped_queries_and_lexical_ranking(self):
        claim = "PROS1 and GAS6 activate MERTK efferocytosis in retinal pigment epithelium."
        caps, long_w = extract_claim_focal_tokens(claim)
        self.assertIn("PROS1", caps)
        self.assertIn("MERTK", caps)
        self.assertIn("efferocytosis", long_w)
        qs = build_claim_scoped_queries(["macular degeneration"], ["ABCA1", "CFH"], claim)
        self.assertGreaterEqual(len(qs), 4)
        self.assertIn('"PROS1"[Title/Abstract]', qs[0])
        self.assertIn('"efferocytosis"[Title/Abstract]', qs[0])

        mock_db = {
            "100001": {
                "exists": True,
                "title": "Review of ABCA1 and CFH pathways in macular degeneration",
                "abstract": "Broad overview of complement and lipid transport in macular degeneration.",
                "mesh": ["Macular Degeneration"],
                "pubtypes": ["Review"],
            },
            "100002": {
                "exists": True,
                "title": "PROS1 and GAS6 drive MERTK efferocytosis in macular degeneration RPE",
                "abstract": "Primary experimental study showing MERTK efferocytosis rescue by PROS1.",
                "mesh": ["Macular Degeneration"],
                "pubtypes": ["Journal Article"],
            },
        }
        slots = [{"slot": 1, "pmid": "NO_CITATION", "claim": claim}]
        out = verify_and_fill_citations(
            slots,
            disease_terms=["macular degeneration"],
            entity_terms=["ABCA1", "CFH"],
            live_entrez=False,
            claim_scoped=True,
            mock_entrez_records=mock_db,
        )
        self.assertEqual(out[0]["final_pmid"], "100002")
        self.assertEqual(out[0]["status"], "verified_entrez_handoff")


@retry_limit(2)
def run_all():
    canary_gate(lambda: os.path.exists(os.path.join(ROOT, "star_audit", "core.py")), "Verify star_audit package exists")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestStarAuditSDK)
    res = unittest.TextTestRunner(verbosity=2).run(suite)
    if not res.wasSuccessful():
        sys.exit(1)


if __name__ == "__main__":
    run_all()
