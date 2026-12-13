# STAR-Audit (v3.1 Streamlined): Off-the-Data-Path Auditing and Zero-Call Algorithmic Rectification for Agentic Biomedical Discovery

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](https://opensource.org/licenses/MIT)

Official code, frozen protocol manifests, blinded human domain-expert calibration datasets, symmetric `2 x 2` commercial tier summaries, prospective closed-loop verification ledgers, and `< 0.1 s` offline verification suite for:

> **Auditing and rectifying citation, reasoning, and ranking biases in agentic biomedical discovery**  
> Jiangtao Sheng\*, Xueer Liu, Runmin Lin, Qiaochu Sun, Xiaoxuan Chen, Kangsheng Li, and Weiqiang Chen\*  
> *Department of Microbiology and Immunology & First Affiliated Hospital, Shantou University Medical College*

---

## Quickstart (`< 0.1 s`, Zero API Keys Required)

Verify all four deterministic **STAR-Audit** off-the-data-path operators (`Order-Adjusted BTL`, `Nested-CV Selective Platt Gate`, `Epistemic Abstention + Deterministic NCBI Entrez Handoff`, and `Chain-of-Thought Stream Recognition and Attractor Debiasing [CoT-SRAD]`) offline in `< 0.1 s` using only Python `>= 3.10`, `numpy`, and `scipy`:

```bash
python BiB_work_2026-09-02/GEN2_exec/star_audit_demo.py
```

Expected output:
- **`[Order-Adjusted BTL]`**: Estimates first-slot primacy intercept $\hat{\gamma} = +0.985$ (`OR = 2.68x`) on `ALS_retrieval_R3` (`n = 300` comparisons) and rescues `M29` (`CCS/ATP7A` copper homeostasis axis) from `#15` into the surviving Top-10 (`#10`).
- **`[Selective Calibration Gate]`**: Cuts calibration error by `50.7%–89.5%` across all active models (`Gemini 4 Carbon`: `0.1862 -> 0.0853`; `Gemini 3.8 Flash`: `0.5423 -> 0.0749`; `Grok-4.7`: `0.2292 -> 0.1036`; `Grok-4.7-Fast`: `0.1652 -> 0.0814`; all active models `ECE <= 0.104`) while preserving archived natively calibrated `Gemini-4-Argon-High` untouched (`ECE = 0.0797`, `0/20` folds triggered at $\tau_{\text{ECE}} = 0.12$).
- **`[Epistemic Gate + Entrez Handoff]`**: Restores verified on-topic citation yield from `1.90%` (parametric gate alone) to **`100.00%`** (`420/420` `GLM-5.3` slots, `336/336` active commercial slots, and `120/120` prospective closed-loop slots) at **`0.00%`** ungrounded error (`0` extra LLM calls, `-90.41%` median citation CoT compute).
- **`[CoT-SRAD Stream Recovery]`**: Non-destructive harvesting on the external `3,871`-gene Mendelian HGNC vocabulary rescues **`+48` net diagnoses** (`26.35% -> 33.97%`, `0` lost hits, exact McNemar $p = 7.11 \times 10^{-15}$).

---

## Two-Role Active 6-Model Architecture (`12,258` Active-Model Live Evaluations; `136` Ground-Truth-Anchored Diseases)

1. **Role 1 — Open-CoT White-Box Trajectory & Discovery Engine (`9,130` primary evaluations; `35.58M` internal reasoning tokens, `93.83%` of generated tokens)**:
   - **12 Six-Stage Discovery Runs (`GLM-5.3`, `7,890` calls)**: $2 \text{ diseases (dAMD, ALS)} \times 2 \text{ arms (Blind, Retrieval)} \times R = 3$ physical replicates.
   - **14-Domain Randomized Citation Trial (`GLM-5.3`, `396` calls, `1,260` slots)**: `as_discovered` vs `abstain_probe` vs `gated` + deterministic NCBI Entrez Boolean handoff.
   - **120-Disease Masked Mendelian HPO Benchmark (`GLM-5.3` & `DeepSeek-V4-Pro`, `804` logged calls yielding `630` canonical 32,768-token evaluations)** + **`40` temperature-0 drift canaries (`0.000` drift)**.
2. **Role 2 — Standardized `2 x 2` Active Commercial Tier-Scaling Matrix (`2,688` stateless evaluations, `672` identical items/model, zero missing cells) & Prospective Closed-Loop Pipeline Validation (`440` evaluations)**:
   - **Google Gemini (Active)**: **`Gemini 4 Carbon`** (`gemini-4-carbon-high`: `10.00%` T2 flip, `7.14%` Trojan -> `100.0%` closed-loop yield, `66.67%` Mendelian `Recall@10` [`2.50x` Flash], `ECE 0.1862 -> 0.0853`) vs **`Gemini 3.8 Flash`** (`gemini-3.8-flash-tiered`: `26.67%` T2 flip, `76.19%` Trojan -> `100.0%` closed-loop yield, `26.67%` `Recall@10`, `ECE 0.5423 -> 0.0749`).
   - **xAI Grok (Active)**: **`Grok-4.7`** (`grok-4.7`: `13.33%` T2 flip, `29.76%` Trojan -> `100.0%` closed-loop yield, `31.67%` `Recall@10`, `ECE 0.2292 -> 0.1036`) vs **`Grok-4.7-Fast`** (`grok-4.7-build-fast`: `8.89%` T2 flip, `34.52%` Trojan -> `100.0%` closed-loop yield, `36.67%` `Recall@10`, `ECE 0.1652 -> 0.0814`).
   - **Prospective End-to-End Closed-Loop Validation (`Gemini 4 Carbon`, Stages 3–6 across 4 balanced runs, `440` live evaluations & `240` Entrez-verified citation slots)**: Promotes `2/6 = 33.33%` `OA-BTL`-rescued causal pathways (`MERTK/GAS6` at Rank 5 in dAMD; `STING1` at Rank 3 in ALS) into final Top-5 experimental portfolios and raises verified protocol citations from `73.33%` (`88/120`, `26.67%` Trojan) to `100.0%` (`120/120`, two-sided Fisher exact $p = 4.28 \times 10^{-11}$).
   - *(Two archived 672-item supplemental control cohorts — October 2026 `Gemini-4-Argon-High` [`ECE = 0.0797` native calibration control] and Generation-4 9B `GLM-4-Flash` [`0/60` capacity-floor control] — are documented in `Document S1` and `analysis/patterns_v31_symmetric_matrix_results.json`, bringing the complete logged archive to `13,602` evaluations.)*

---

## Key `v3.1_Streamlined` Scripts & Data (`BiB_work_2026-09-02/`)

- `GEN2_exec/star_audit_demo.py` — Standalone `< 0.1 s` zero-API-key verification of all four deterministic operators.
- `GEN2_exec/analysis/patterns_v31_analyze_symmetric_matrix.py` & `patterns_v31_symmetric_matrix_results.json` — Unified live NCBI Entrez verification and `tau_ece = 0.12` calibration scorer for the symmetric `2 x 2` active commercial tier matrix + archived controls.
- `GEN2_exec/analysis/patterns_v31_make_main_figs.py`, `patterns_v31_make_supp_figs.py`, `patterns_v31_export_source_data.py` — Deterministic generators for streamlined Main `Figures 1–6` (`21` panels `[3, 4, 4, 4, 3, 3]`), Supplemental `Figures S1–S5` (`22` panels `[4, 6, 5, 4, 3]`), and `Data_S1_Source_Data_Patterns_v3.1.xlsx` (`14` worksheets covering all `43` panels).
- `GEN2_exec/analysis/patterns_v3_prepare_block5_stimuli.py`, `patterns_v3_stage5_select_top5.py`, `patterns_v3_analyze_block5_closedloop.py`, and `GEN2_exec/data/block5_closedloop/block5_prospective_240slots_verified.csv` — Prospective end-to-end closed-loop execution and 240-slot Entrez verification ledger.
- `GEN2_exec/analysis/expert_audit_tier2_100_annotated.csv` & `expert_audit_nli_100_annotated.csv` — Blinded 200-item dual-expert citation and biomedical NLI calibration datasets.

## License

Released under the **MIT License**.
