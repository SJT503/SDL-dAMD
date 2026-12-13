# STAR-Audit (v3.0 Closed-Loop): Off-the-Data-Path Auditing and Zero-Call Algorithmic Rectification for Agentic Biomedical Discovery

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](https://opensource.org/licenses/MIT)

Official code, frozen protocol manifests, blinded human domain-expert calibration datasets, prospective closed-loop verification ledgers, and offline verification suite for:

> **Auditing and correcting ranking, citation, and reasoning failures in agentic biomedical discovery**  
> Jiangtao Sheng\*, Xueer Liu, Runmin Lin, Qiaochu Sun, Xiaoxuan Chen, Kangsheng Li, and Weiqiang Chen\*  
> *Department of Microbiology and Immunology & First Affiliated Hospital, Shantou University Medical College*

---

## Quickstart (`< 0.1 s`, Zero API Keys Required)

Verify all four deterministic **STAR-Audit** post-processing operators (`Module 1: Order-Adjusted BTL`, `Module 2: Selective LORO/LODO Platt Gate`, `Module 3: Epistemic Abstention + Closed-Loop Entrez Handoff`, and `Module 4: CoT-SRAD Stream Harvesting`) offline in `< 0.1 s` using only Python `>= 3.10`, `numpy`, and `scipy`:

```bash
python BiB_work_2026-09-02/GEN2_exec/star_audit_demo.py
```

Expected output:
- **`[Module 1 | OA-BTL]`**: Estimates Slot-A primacy intercept $\hat{\gamma} = +0.985$ (`OR = 2.68x`) on `ALS_retrieval_R3` (`n = 300` matches) and rescues `M29` (`CCS/ATP7A` copper axis) from `#15` into the surviving Top-10 (`#10`).
- **`[Module 2 | Selective Calibration Gate]`**: Preserves natively well-calibrated `Gemini-4-Argon-High` (`ECE = 0.0797`, `0/20` folds triggered at $\tau_{\text{ECE}} = 0.12$) while cutting `Gemini-3.8-Flash` (`0.5423 -> 0.0749`) and `Grok-4.7-Fast` (`0.1652 -> 0.0814`).
- **`[Module 3 | Epistemic Gate + Entrez Handoff]`**: Restores verified on-topic citation yield from `1.90%` (`Module 3a` alone) to **`100.00%`** (`420/420` retrospective slots and `120/120` prospective closed-loop slots) at **`0.00%`** ungrounded error (`0` extra LLM calls).
- **`[Module 4 | CoT-SRAD]`**: Non-destructive `Module 4a` on the external `3,871`-gene Mendelian HGNC vocabulary rescues **`+48` net diagnoses** (`26.35% -> 33.97%`, `0` lost hits, exact McNemar $p = 7.11 \times 10^{-15}$).

---

## Five-Block Evaluation Architecture (`12,258` Live Agent Invocations)

- **Block 1 (`Parent Multi-Agent Pipeline`)**: `12` six-stage end-to-end discovery campaigns (`2` neurodegenerative diseases [`dAMD`, `ALS`] $\times$ `2` evidence regimes [`Entity-Masked Blind`, `Retrieval-Grounded`] $\times$ `3` replicates = `7,692` stateless invocations).
- **Block 2 (`Factorial Grounding Benchmark, Exp B`)**: `2,820` citation-slot evaluations across `GLM-5.3` and `DeepSeek-V4-Pro` under `Unverified Parametric` vs `Module 3a` epistemic gating + `Module 3b` deterministic NCBI Entrez Boolean handoff (`420/420 = 100.0%` verified yield).
- **Block 3 (`Masked Mendelian HPO Dosage Benchmark, Exp C-v4`)**: `630` zero-hint masked rare-disease phenotype diagnoses (`20` diseases, `120` clinical profiles) benchmarking `CoT-SRAD` across the external `3,871`-gene Mendelian HGNC vocabulary.
- **Block 4 (`Cross-Ecosystem Judge & Calibration Matrix`)**: `672` bidirectional evaluations across `Gemini-4-Argon-High` (historical Oct 2026 snapshot; retired Dec 2026), `Gemini-3.8-Flash`, `Grok-4.7`, and `Grok-4.7-Fast`.
- **Block 5 (`Prospective End-to-End Closed-Loop Pipeline Validation`)**: `440` live stateless `Gemini 4 Carbon` (`gemini-4-carbon-high`) evaluations (`40` Stage-3 dossiers + `360` Stage-4 bidirectional Tournament II verdicts + `40` Stage-6 protocols across `dAMD_blind_R1`, `dAMD_retrieval_R1`, `ALS_blind_R2`, and `ALS_retrieval_R3`) plus `240` live NCBI Entrez-verified citation slots (`33.33%` [`2/6`] extinguished causal pathways promoted into final Top-5 experimental portfolios [`M23: MERTK/GAS6` at `#5` and `M18: STING1` at `#3`]; `100.0%` pairwise order consistency; `120/120 = 100.0%` verified on-topic protocol grounding vs `73.33%` ungated [$26.67\%$ Trojan horse misattribution], two-sided Fisher exact $p = 4.28 \times 10^{-11}$).

---

## Repository Structure (`BiB_work_2026-09-02/GEN2_exec/`)

- `star_audit_demo.py` — Self-contained `< 0.1 s` offline verification script (works both inside the repository and as a standalone single file).
- `gen2_call.py`, `gen2_blind.py`, `gen2_pubmed.py`, `btl.py`, `gen2_canary.py` — Core deterministic execution harness, forbidden-token lexical scanner, NCBI Entrez client, Hunter-MM BTL solver, and `temperature = 0` canary monitor.
- `run_parent.py`, `run_expB_gen2.py`, `run_expC_v4.py`, `run_grok_cross_ecosystem.py` — Blocks 1–4 multi-agent evaluation runners (`11,818` live invocations).
- `analysis/patterns_v3_prepare_block5_stimuli.py`, `analysis/workflow_block5_stage3_stage4.py`, `analysis/patterns_v3_stage5_select_top5.py`, `analysis/workflow_block5_stage6_protocols.py`, `analysis/patterns_v3_analyze_block5_closedloop.py` — Block 5 prospective closed-loop execution and live NCBI Entrez verification pipeline (`440` live `gemini-4-carbon-high` invocations + `240` verified protocol citation slots in `data/block5_closedloop/block5_prospective_240slots_verified.csv` and `analysis/patterns_v3_block5_closedloop_results.json`).
- `analysis/nc_upgrade_A1_A4_btl_validation.py`, `analysis/nc_upgrade_A2_module3_handoff.py`, `analysis/nc_upgrade_A3_A7_expc_calibration.py`, `analysis/nc_upgrade_A5_part1_tier2_and_cot_boxes.py`, `analysis/nc_upgrade_A5_part2_nli_audit.py` — Monte Carlo identifiability proofs, closed-loop Entrez Boolean handoff (`1,049` cached candidate PMIDs), external `3,871`-HGNC `CoT-SRAD` ablation, and blinded `200`-item dual-expert audits (`expert_audit_tier2_100_annotated.csv`, `expert_audit_nli_100_annotated.csv`).
- `analysis/patterns_v3_make_main_figs.py`, `analysis/patterns_v3_make_supp_figs.py`, `analysis/patterns_v3_export_source_data.py` — Deterministic 6-Main-Figure (`30`-panel, `Figures 1–6`), 4-Supplemental-Figure (`14`-panel, `Figures S1–S4`), and `Data_S1_Source_Data_Patterns_v3.0.xlsx` (`12`-worksheet) generators.

## License

Released under the **MIT License**. Source data (`Data_S1_Source_Data_Patterns_v3.0.xlsx`), frozen protocol manifests, PubMed Entrez verification caches, Block 5 prospective closed-loop verification ledgers (`block5_prospective_240slots_verified.csv`), and 200-item blinded domain-expert calibration datasets are included directly in this repository.
