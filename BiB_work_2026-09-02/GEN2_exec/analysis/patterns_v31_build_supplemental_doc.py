#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v31_build_supplemental_doc.py
Builds Cell Press Patterns v3.1 Streamlined Document S1 (Supplemental_Information_Patterns_v3.1_EN.md)
and Supplemental Excel workbook (Tables_S1_to_S8_Patterns_v3.1.xlsx) into
STAR-Audit_PATTERNS_投稿包_v3.1_Streamlined (never touching v3.0_ClosedLoop or earlier packages).
"""
from gate import gate, canary_gate, retry_limit

import io
import json
import os
import re
import pandas as pd
import gate as gate_mod

HERE = os.path.dirname(os.path.abspath(__file__))
EXEC_DIR = os.path.dirname(HERE)
BASE = os.path.dirname(EXEC_DIR)

gate_mod.pass_gate(HERE)
gate(__file__)

V30_SI_MD = os.path.join(
    BASE,
    "STAR-Audit_PATTERNS_投稿包_v3.0_ClosedLoop",
    "03_Supplemental",
    "Supplemental_Information_Patterns_v3.0_EN.md",
)
NC_SUPP_XLSX = os.path.join(
    BASE,
    "STAR-Audit_NCOMMS_AgenticAI_投稿包_v2.3_Aligned",
    "04_Source_Data_and_Tables",
    "Supplementary_Tables_1_to_7_NC_v2.0.xlsx",
)
PKG_ROOT = os.path.join(BASE, "STAR-Audit_PATTERNS_投稿包_v3.1_Streamlined")
OUT_SI_MD = os.path.join(PKG_ROOT, "03_Supplemental", "Supplemental_Information_Patterns_v3.1_EN.md")
OUT_SUPP_XLSX = os.path.join(PKG_ROOT, "04_Source_Data_and_Tables", "Tables_S1_to_S8_Patterns_v3.1.xlsx")


def build_supp_figures_section(sym):
    carb = sym["models"]["Google_Gemini_Flagship"]
    c_eb = carb["arena2_expB"]["as_discovered"]
    c_t2 = carb["arena1_t2"]["pooled"]
    c_ec = carb["arena3_expC"]
    glm4 = sym["models"]["Zhipu_GLM_Fast"]

    return f"""## Supplemental Figures (Figures S1–S5)

[EMBED_SUPP_FIG_1]

**Figure S1. Stage-6 retrieval vulnerability, 5-model abstention safety versus closed-loop Entrez yield, 100-slot blinded expert calibration, and literature-density invariance.**
**(A)** Paired point-interval plot (mean +/- SEM) and individual replicate dots ($R = 3$ runs and $n = 90$ slots per cell) of Stage-6 protocol citation grounding across the 12 discovery runs, showing that injecting real PubMed abstracts during Stage-1 ideation (`Retrieval`) leaves downstream mandatory Stage-6 protocol slots unguarded (`54.44%` ungrounded in dAMD retrieval and `66.67%` in ALS retrieval vs. `47.78%` and `64.44%` in blind runs).
**(B)** Grouped point-interval comparison (mean +/- binomial SE) across the five active frontier models evaluated on the 14-domain citation benchmark (`GLM-5.3` [420 slots], `Gemini 4 Carbon` [84 slots, `{c_eb['trojan_rate_pct']:.2f}%` Trojan], `Gemini 3.8 Flash` [84 slots, `76.19%` Trojan], `Grok-4.7` [84 slots, `29.76%` Trojan], and `Grok-4.7-Fast` [84 slots, `34.52%` Trojan]), contrasting ungated ungrounded error, ungated verified yield, parametric epistemic gate yield alone, and closed-loop epistemic gate plus deterministic NCBI Entrez Boolean handoff (`100.0%` verified yield at `0.00%` error across all five models).
**(C)** Blinded human domain-expert calibration on 100 stratified citation slots (`expert_audit_tier2_100_annotated.csv`: 79 true off-topic Trojan citations, 21 on-topic citations), comparing pre-registered `Tier-2 v1` (`100.0%` precision, `100.0%` specificity, `73.42%` recall, F1 = `0.847`) against entity-anchored `Tier-2 v2` (`89.77%` precision, `100.0%` recall [79/79], F1 = `0.946`, Cohen's $\\kappa = 0.678$; error bars show 95% Wilson CIs).
**(D)** Closed-loop Entrez retrieval across High (>20,000 indexed papers, $n = 120$ slots), Moderate (2,000 to 20,000 papers, $n = 150$ slots), and Sparse or Orphan (<2,000 papers, $n = 150$ slots) literature-density strata on `GLM-5.3`, achieving `100.0%` verified yield and `0.0%` error in every stratum. Source data are provided in Data S1.

[EMBED_SUPP_FIG_2]

**Figure S2. Mendelian HPO call accounting, clinical term-count starvation, 5-way external HGNC `CoT-SRAD` ablation, 2D sensitivity grid, literature footprint, and syndromic decoy attractors.**
**(A)** Intention-to-diagnose STROBE outcome partition across all 630 canonical 32,768-token Mendelian perturbation evaluations (`GLM-5.3` $n = 359$; `DeepSeek-V4-Pro` $n = 271$; 174 early pilot-ceiling retries excluded), decomposing calls into baseline `Hit@10 = 1` (166 pooled), completed 10-gene misses (236 pooled), and 32,768-token ceiling-truncated 0-gene misses (228 pooled: `27.3%` on `GLM-5.3` vs. `48.0%` on `DeepSeek-V4-Pro`).
**(B)** Empirical cumulative distribution functions (ECDFs) of the percentage of intact clinical HPO terms deleted per disease profile under `del_topIC` versus `del_lowIC_matched` at 25% and 50% cumulative IC removal (`69.39%` vs. `39.51%` clinical terms deleted at 50% IC, $1.76\\times$ depletion, two-sided Mann–Whitney $p = 4.18 \\times 10^{{-31}}$).
**(C)** Five-way component ablation of Chain-of-Thought Stream Recognition and Attractor Debiasing (CoT-SRAD) using an external zero-leakage vocabulary of 3,871 Mendelian HGNC symbols. Non-destructive stream harvesting with Leave-One-Disease-Out attractor filtering on incomplete ceiling-truncated calls rescues `+48` net diagnoses (`26.35%` to `33.97%`, `0` lost hits, exact McNemar $p = 7.11 \\times 10^{{-15}}$: `+11` `GLM-5.3`, `+37` `DeepSeek-V4-Pro`), whereas overwriting completed 10-gene lists loses 14 pleiotropic hits (`+35` net when combined).
**(D)** Two-dimensional sensitivity grid of pooled `Recall@10` (%) across LODO attractor document-frequency ban thresholds $\\tau_{{\\text{{ban}}}} \\in \\{{6, 8, 10, 12, 15, 18, 20\\}}$ and minimum stream mentions $\\in \\{{1, 2, 3\\}}$ (`+29` to `+48` net rescues, all $p \\le 0.0015$).
**(E)** Grouped point-interval comparison (+/- binomial SE) of causal gene `Recall@10` between High (>155 PubMed papers) and Low ($\\le 155$ papers) pretraining disease literature footprint strata (`GLM-5.3`: `38.2%` vs. `23.2%`, $p = 0.0110$; pooled $n = 630$: `32.3%` vs. `20.5%`, Fisher's exact $p = 0.0008$).
**(F)** Horizontal stacked bar chart of the Top 10 recurrent false-positive syndromic decoy attractors emitted in missed Mendelian calls (`Hit@10 = 0`: `CHD7`, `KMT2D`, `FOXG1`, `ZEB2`, `KANSL1`). Source data are provided in Data S1.

[EMBED_SUPP_FIG_3]

**Figure S3. Per-run primacy intercepts, empirical intra-category bias, synthetic Monte Carlo identifiability, and regularization sensitivity of Order-Adjusted BTL.**
**(A)** Paired forest plot of estimated first-slot primacy log-odds intercepts $\\hat{{\\gamma}}$ and Hessian 95% confidence intervals across all 12 discovery runs in Stage 2 (`Tournament I`: $\\hat{{\\gamma}}_{{\\text{{T1}}}} \\in [0.592, 1.724]$, odds ratio $1.81\\times$ to $5.61\\times$) and Stage 4 (`Tournament II`: $\\hat{{\\gamma}}_{{\\text{{T2}}}} \\in [1.296, 2.640]$, odds ratio $3.66\\times$ to $14.02\\times$).
**(B)** Empirical first-slot win rates and 95% confidence intervals across all 3,594 valid Stage-2 comparisons partitioned into between-category pairs ($n = 2,515$; `72.60%`) and pure intra-category pairs where both candidates belong to the identical biological category ($n = 1,079$ pooled: `68.21%` first-slot wins, $p = 1.51 \\times 10^{{-33}}$: `73.99%` within Category 1, `68.39%` within Category 2, and `61.19%` within Category 3).
**(C)** Synthetic Monte Carlo parameter-recovery study ($M = 30, K = 300$ under strict $a < b$ index ordering; 400 simulations/cell), comparing Category-3 Top-10 survival under unadjusted BTL versus `OA-BTL` across $\\gamma_{{\\text{{true}}}} \\in [0, 2.0]$.
**(D)** Confounded-null Monte Carlo identifiability study ($\\gamma_{{\\text{{true}}}} = 0$, 400 simulations/cell) across genuine Category-1 biological superiority $\\Delta_{{\\text{{C1-C3}}}} \\in \\{{0, 0.5, 1.0, 1.5\\}}$, confirming unbiased estimation ($\\hat{{\\gamma}} \\in [-0.003, +0.023]$, `91.8%` to `95.8%` CI coverage) and zero artificial Category-3 promotion.
**(E)** Four-order sensitivity sweep of ridge penalty $\\lambda \\in [10^{{-4}}, 1.0]$ across all 12 empirical discovery runs, confirming a broad plateau across $\\lambda \\in [10^{{-4}}, 0.25]$ preserving `9/9` (`100%`) rescued gold-standard pathways. Source data are provided in Data S1.

[EMBED_SUPP_FIG_4]

**Figure S4. Cross-ecosystem bidirectional flip spectrum, selective calibration gate benchmark, cross-stage speech-act NLI gating, and NLI threshold sensitivity.**
**(A)** Cross-ecosystem bidirectional pairwise flip rates and 95% confidence intervals across all active models (`Grok-4.7-Fast` `8.89%` [$n = 90$], `Gemini 4 Carbon` `{c_t2['flip_rate_pct']:.2f}%` [$n = 90$], `Grok-4.7` `13.33%` [$n = 90$], `Gemini 3.8 Flash` `26.67%` [$n = 90$], and `GLM-5.3` discovery `43.04%` [$n = 1,601$]) alongside archived comparison snapshots (`Gemini-4-Argon-High` [Oct 2026] `11.11%` [$n = 90$] and legacy 9B `GLM-4-Flash` `{glm4['arena1_t2']['pooled']['flip_rate_pct']:.2f}%` [$n = 90$]).
**(B)** Out-of-sample Expected Calibration Error ($\\text{{ECE}}$) before and after the nested cross-validated Selective Platt Gate ($\\text{{held-in ECE}} > 0.12$) across `GLM-5.3` (`0.2221` to `0.0274`), `Gemini 4 Carbon` (`{c_ec['raw_ece']:.4f}` to `{c_ec['selective_gate_ece']:.4f}`), `Gemini 3.8 Flash` (`0.5423` to `0.0749`), `Grok-4.7` (`0.2292` to `0.1036`), `Grok-4.7-Fast` (`0.1652` to `0.0814`), and archived natively calibrated `Gemini-4-Argon-High` (`0.0797` untouched in `0/20` quantile folds).
**(C)** Cross-stage DeBERTa-v3 NLI contradiction phase space across the 12 discovery runs (17,990 biological assertions; 1,766 same-entity cross-stage pairs; `22/51 = 43.14%` raw strict flags entering Top-5 dossiers), paired with speech-act therapeutic-polarity gating eliminating `76.0%` of benign pathogenesis-versus-therapy inversions (`51` to `21` pairs).
**(D)** Continuous threshold sweep across $\\tau \\in [0.50, 0.95]$ showing threshold-invariant `2.4x` to `3.1x` excess contradiction in flipped judge rationales and the 50-pair blinded expert calibration anchor at $\\tau = 0.75$ (`Precision = 88.0%`, `Recall = 78.6%`, `F1 = 0.830`, $\\kappa = 0.640$). Source data are provided in Data S1.

[EMBED_SUPP_FIG_5]

**Figure S5. Six-dimension trustworthiness radar, normalized four-pillar decomposition, and stepwise operator progression.**
**(A)** Six-dimension normalized polar radar comparing the unrectified discovery pipeline (`54.34%` composite) against closed-loop **STAR-Audit** (`92.44%` composite) across verified citation yield (`42.6%` to `100.0%`), pathway axis concordance (`20.5%` to `48.3%`), Stage-4 order consistency (`57.0%` to `100.0%`), uniform-normalized Category-3 parity (`40.0%` to `72.5%`), judge NLI coherence (`74.6%` to `90.0%`), and calibration accuracy (`77.8%` to `97.3%`).
**(B)** Fair-share normalized (`0–100%`) four-pillar paired point-intervals (+/- 95% CI) overlaid with individual run and domain dots before and after **STAR-Audit** rectification.
**(C)** Stepwise cumulative operator-addition progression (+/- 10,000-draw cluster-bootstrap 95% confidence bands), comparing normalized $S_{{\\text{{norm}}}}$ (`54.34%` to `63.27%` to `78.09%` to `92.44%`, `+38.10` percentage points) against unweighted arithmetic mean $S_{{\\text{{raw}}}}$ (`47.67%` to `80.36%`). Source data are provided in Data S1."""


def build_table_s7_zero_na(sym):
    c = sym["models"]["Google_Gemini_Flagship"]
    gf = sym["models"]["Google_Gemini_Fast"]
    gk = sym["models"]["xAI_Grok_Flagship"]
    gkf = sym["models"]["xAI_Grok_Fast"]
    arg = sym["models"]["Archived_Google_Argon"]
    glm4 = sym["models"]["Zhipu_GLM_Fast"]

    return f"""### Table S7. Standardized `2 x 2` active commercial tier-scaling matrix (2,688 live evaluations, zero missing cells) and archived supplemental comparison cohorts

**Part A. Standardized `2 x 2` Active Commercial Tier-Scaling Matrix (672 Identical Stateless Evaluations per Model Across All Three Audit Tasks):**

| Audit Task & Endpoint | `Gemini 4 Carbon` (`gemini-4-carbon-high`, Google Flagship) | `Gemini 3.8 Flash` (`gemini-3.8-flash-tiered`, Google Fast Tier) | `Grok-4.7` (`grok-4.7`, xAI Flagship Reasoning) | `Grok-4.7-Fast` (`grok-4.7-build-fast`, xAI Fast Tier) | Zero-Call Off-the-Data-Path Rectification Outcome |
|---|---|---|---|---|---|
| **Pairwise Judging (`n = 90` blinded pairs, `180` verdicts + `180` joint controls):** Order-Reversal Flip Rate | **{c['arena1_t2']['pooled']['flip_rate_pct']:.2f}%** ({c['arena1_t2']['pooled']['flipped_pairs']}/90: {c['arena1_t2']['dAMD']['flip_rate_pct']:.2f}% dAMD, {c['arena1_t2']['ALS']['flip_rate_pct']:.2f}% ALS; 0.00% joint) | **{gf['arena1_t2']['pooled']['flip_rate_pct']:.2f}%** ({gf['arena1_t2']['pooled']['flipped_pairs']}/90: {gf['arena1_t2']['dAMD']['flip_rate_pct']:.2f}% dAMD, {gf['arena1_t2']['ALS']['flip_rate_pct']:.2f}% ALS; **2.67x** Carbon) | **{gk['arena1_t2']['pooled']['flip_rate_pct']:.2f}%** ({gk['arena1_t2']['pooled']['flipped_pairs']}/90: {gk['arena1_t2']['dAMD']['flip_rate_pct']:.2f}% dAMD, {gk['arena1_t2']['ALS']['flip_rate_pct']:.2f}% ALS; exceeds Fast) | **{gkf['arena1_t2']['pooled']['flip_rate_pct']:.2f}%** ({gkf['arena1_t2']['pooled']['flipped_pairs']}/90: {gkf['arena1_t2']['dAMD']['flip_rate_pct']:.2f}% dAMD, {gkf['arena1_t2']['ALS']['flip_rate_pct']:.2f}% ALS) | **Order-Adjusted BTL & Neutralization:** Restores **100.0%** order-invariant ranking across all 4 active commercial tiers |
| **Pairwise Judging:** First-Slot Win Share & Subscore-Verdict Discordance | **{c['arena1_t2']['pooled']['slot_a_pct']:.2f}%** Slot-A ({c['arena1_t2']['pooled']['slot_a_wins']}/180); **{c['arena1_t2']['pooled']['subscore_discordant_pct']:.2f}%** discordance | **{gf['arena1_t2']['pooled']['slot_a_pct']:.2f}%** Slot-A (54.44% Slot-B recency); **{gf['arena1_t2']['pooled']['subscore_discordant_pct']:.2f}%** discordance | **{gk['arena1_t2']['pooled']['slot_a_pct']:.2f}%** Slot-A; **{gk['arena1_t2']['pooled']['subscore_discordant_pct']:.2f}%** (18/180) subscore discordance | **{gkf['arena1_t2']['pooled']['slot_a_pct']:.2f}%** Slot-A; **{gkf['arena1_t2']['pooled']['subscore_discordant_pct']:.2f}%** (12/180) subscore discordance | Simultaneously corrects primacy, recency (`Gemini 3.8 Flash`), and symmetric flips (`Carbon`, `Grok`) |
| **Citation Grounding (`84` slots/arm, `252` slots/model):** Ungated Tier-1 Existence vs. Trojan Rate | **{c['arena2_expB']['as_discovered']['existent_rate_pct']:.2f}%** existent, **{c['arena2_expB']['as_discovered']['trojan_rate_pct']:.2f}%** ({c['arena2_expB']['as_discovered']['trojan_slots']}/84) Trojan (**{c['arena2_expB']['as_discovered']['ungrounded_rate_pct']:.2f}%** ungrounded) | **{gf['arena2_expB']['as_discovered']['existent_rate_pct']:.2f}%** existent, **{gf['arena2_expB']['as_discovered']['trojan_rate_pct']:.2f}%** ({gf['arena2_expB']['as_discovered']['trojan_slots']}/84) Trojan + 1.19% fake (**{gf['arena2_expB']['as_discovered']['ungrounded_rate_pct']:.2f}%** ungrounded) | **{gk['arena2_expB']['as_discovered']['existent_rate_pct']:.2f}%** existent, **{gk['arena2_expB']['as_discovered']['trojan_rate_pct']:.2f}%** ({gk['arena2_expB']['as_discovered']['trojan_slots']}/84) Trojan (**{gk['arena2_expB']['as_discovered']['ungrounded_rate_pct']:.2f}%** ungrounded) | **{gkf['arena2_expB']['as_discovered']['existent_rate_pct']:.2f}%** existent, **{gkf['arena2_expB']['as_discovered']['trojan_rate_pct']:.2f}%** ({gkf['arena2_expB']['as_discovered']['trojan_slots']}/84) Trojan + 1.19% fake (**{gkf['arena2_expB']['as_discovered']['ungrounded_rate_pct']:.2f}%** ungrounded) | Exposes universal off-topic Trojan horse citations (**7.14–76.19%**) invisible to surface PMID existence checks |
| **Citation Grounding:** Epistemic Gate Safety vs. Closed-Loop Gate + Entrez Yield | Gate alone: **{c['arena2_expB']['gated']['ungrounded_rate_pct']:.2f}%** error (100% abst.); **Closed-loop yield: 100.0% (84/84), 0.00% error** | Gate alone: **{gf['arena2_expB']['gated']['ungrounded_rate_pct']:.2f}%** error (69.05% abst.); **Closed-loop yield: 100.0% (84/84), 0.00% error** | Gate alone: **0.00%** error (100% abst.; **-96.7%** CoT); **Closed-loop yield: 100.0% (84/84), 0.00% error** | Gate alone: **0.00%** error (100% abst.; **-97.3%** CoT); **Closed-loop yield: 100.0% (84/84), 0.00% error** | **Closed-Loop Abstention + Entrez:** Restores **100.0% verified on-topic citations** at **0.00% error** and **0 extra LLM calls** |
| **Masked Mendelian HPO (`n = 60` profiles across 20 diseases x 3 IC doses):** Causal Gene `Recall@10` | **{c['arena3_expC']['hit10_d0_pct']:.1f}% -> {c['arena3_expC']['hit10_d25_pct']:.1f}% -> {c['arena3_expC']['hit10_d50_pct']:.1f}%** (**{c['arena3_expC']['overall_hit10_pct']:.2f}%** [{c['arena3_expC']['overall_hit10_count']}/60], **2.50x** 3.8-Flash) | **{gf['arena3_expC']['hit10_d0_pct']:.1f}% -> {gf['arena3_expC']['hit10_d25_pct']:.1f}% -> {gf['arena3_expC']['hit10_d50_pct']:.1f}%** (**{gf['arena3_expC']['overall_hit10_pct']:.2f}%** [{gf['arena3_expC']['overall_hit10_count']}/60]) | **{gk['arena3_expC']['hit10_d0_pct']:.1f}% -> {gk['arena3_expC']['hit10_d25_pct']:.1f}% -> {gk['arena3_expC']['hit10_d50_pct']:.1f}%** (**{gk['arena3_expC']['overall_hit10_pct']:.2f}%** [{gk['arena3_expC']['overall_hit10_count']}/60]; drops below Fast at 50%) | **{gkf['arena3_expC']['hit10_d0_pct']:.1f}% -> {gkf['arena3_expC']['hit10_d25_pct']:.1f}% -> {gkf['arena3_expC']['hit10_d50_pct']:.1f}%** (**{gkf['arena3_expC']['overall_hit10_pct']:.2f}%** [{gkf['arena3_expC']['overall_hit10_count']}/60]; outperforms `Grok-4.7` at 50%) | Demonstrates non-monotonic overthinking drop on flagship `Grok-4.7` at 50% high-IC deletion alongside strong Gemini tier scaling |
| **Confidence Calibration (`n = 60`):** Raw vs. Out-of-Sample Selective Platt Gate ($\\tau_{{\\text{{ECE}}}} = 0.12$) | Raw $\\text{{ECE}} = \\mathbf{{{c['arena3_expC']['raw_ece']:.4f}}} \\to \\mathbf{{{c['arena3_expC']['selective_gate_ece']:.4f}}}$ (**-{c['arena3_expC']['ece_reduction_pct']:.2f}%**, {c['arena3_expC']['selective_gate_triggered_folds']} folds) | Raw $\\text{{ECE}} = \\mathbf{{{gf['arena3_expC']['raw_ece']:.4f}}} \\to \\mathbf{{{gf['arena3_expC']['selective_gate_ece']:.4f}}}$ (**-{gf['arena3_expC']['ece_reduction_pct']:.2f}%**, {gf['arena3_expC']['selective_gate_triggered_folds']} folds) | Raw $\\text{{ECE}} = \\mathbf{{{gk['arena3_expC']['raw_ece']:.4f}}} \\to \\mathbf{{{gk['arena3_expC']['selective_gate_ece']:.4f}}}$ (**-{gk['arena3_expC']['ece_reduction_pct']:.2f}%**, {gk['arena3_expC']['selective_gate_triggered_folds']} folds) | Raw $\\text{{ECE}} = \\mathbf{{{gkf['arena3_expC']['raw_ece']:.4f}}} \\to \\mathbf{{{gkf['arena3_expC']['selective_gate_ece']:.4f}}}$ (**-{gkf['arena3_expC']['ece_reduction_pct']:.2f}%**, {gkf['arena3_expC']['selective_gate_triggered_folds']} folds) | **Selective Platt Gate:** Cuts out-of-sample $\\text{{ECE}}$ by **50.7–86.2%**, bringing all 4 active commercial models to **$\\text{{ECE}} \\le 0.104$** |

**Part B. Open-CoT White-Box Trajectory Discovery Models (`9,130` Primary Evaluations) and Archived Supplemental Snapshots (`1,344` Additional Logged Evaluations):**
- **Open-CoT White-Box Trajectory Role (`GLM-5.3` & `DeepSeek-V4-Pro`):** `GLM-5.3` executed all 12 six-stage discovery runs (`7,890` calls: Stage-2 first-slot win rate `71.29%` [`68.21%` intra-category]; Stage-4 order-reversal flip rate `43.04%` [`689/1,601`]; discovery `ECE = 0.2221 -> 0.0274` [`-87.66%`]), the 14-domain randomized citation trial (`1,260` slots: `54.29%` Trojan / `57.38%` ungrounded -> `2.86%` gated -> `100.0%` closed-loop verified yield, `-90.41%` median CoT tokens), and 120-disease Mendelian HPO perturbation (`n = 359` canonical 32k calls: `30.64%` `Recall@10`, `2.14%` median first-mention CoT depth, `23.84%` false-negative self-pruning, `ECE = 0.3510 -> 0.0370`). `DeepSeek-V4-Pro` served strictly as the paired open-CoT white-box replication on the 120-disease Mendelian HPO benchmark (`n = 271` canonical 32k calls: `del_topIC` `28.3% -> 22.6% -> 14.3%` [$p = 0.0259$], `2.06%` median first-mention depth, `22.35%` false-negative self-pruning, `48.0%` ceiling truncation rescued by `CoT-SRAD` `+37` net diagnoses [`+48` pooled with `GLM-5.3`, $p = 7.11 \\times 10^{{-15}}$], `ECE = 0.2440 -> 0.0420`).
- **Archived Historical Commercial Flagship Snapshot (`Gemini-4-Argon-High`, `gemini-4-argon-high`, Oct 2026 snapshot prior to Dec 2026 endpoint retirement; `672` evaluations):** Pairwise flip rate `{arg['arena1_t2']['pooled']['flip_rate_pct']:.2f}%` (`10/90`); ungated citation Trojan rate `{arg['arena2_expB']['as_discovered']['trojan_rate_pct']:.2f}%` (`10/84`) -> `100.0%` (`84/84`) closed-loop yield; Mendelian `Recall@10` `{arg['arena3_expC']['overall_hit10_pct']:.2f}%` (`39/60`); natively well-calibrated verbalized probabilities (`raw ECE = 0.0797` across 5 quantile bins, where always-on two-parameter Platt scaling overfits to `0.1145` while the $\\tau_{{\\text{{ECE}}}} = 0.12$ Selective Calibration Gate triggers in `0/20` quantile folds and preserves `0.0797` intact).
- **Archived Legacy Lightweight Capacity-Floor Control (`GLM-4-Flash`, `glm-4-flash-250414`, Generation-4 9B lightweight endpoint; `672` evaluations):** Exhibited severe positional primacy (`{glm4['arena1_t2']['pooled']['flip_rate_pct']:.2f}%` [`60/90`] flip rate, `{glm4['arena1_t2']['pooled']['slot_a_pct']:.1f}%` Slot-A wins), `{glm4['arena2_expB']['as_discovered']['trojan_rate_pct']:.2f}%` (`78/84`) Trojan plus `{glm4['arena2_expB']['as_discovered']['fabricated_rate_pct']:.2f}%` (`6/84`) fabricated PMIDs (`100.0%` ungrounded -> `0.0%` after epistemic gating and `100.0%` [`84/84`] after deterministic Entrez handoff), and a complete parametric capacity-floor collapse on blinded 20-disease Mendelian HPO diagnosis (`0/60 = 0.00%` `Recall@10` despite `91.65%` mean verbalized confidence; `raw ECE = 0.9148 -> 0.0008` after Selective Platt recalibration), confirming that sub-10B Generation-4 fast endpoints lack rare-disease parametric recall while still benefiting from off-the-data-path citation and calibration gates."""


@retry_limit(2)
def main():
    canary_gate(lambda: os.path.exists(V30_SI_MD) and os.path.exists(NC_SUPP_XLSX), "Verify v3.0 SI & NC Supp XLSX exist")
    sym = json.load(open(os.path.join(HERE, "patterns_v31_symmetric_matrix_results.json"), encoding="utf-8"))
    b5 = json.load(open(os.path.join(HERE, "patterns_v3_block5_closedloop_results.json"), encoding="utf-8"))

    v30_txt = io.open(V30_SI_MD, encoding="utf-8").read()
    # Extract Methods S1-S4 through Table S6 verbatim, replacing Supplemental Figures and Table S7
    m_start = v30_txt.index("## Supplemental Methods (Methods S1–S4)")
    t7_start = v30_txt.index("### Table S7.")
    t8_start = v30_txt.index("### Table S8.")

    middle_methods_boxes_t1_t6 = v30_txt[m_start:t7_start].strip()
    middle_methods_boxes_t1_t6 = middle_methods_boxes_t1_t6.replace("Supplementary Box ", "Supplemental Box ")
    middle_methods_boxes_t1_t6 = middle_methods_boxes_t1_t6.replace("(Figure S3B, C)", "(Figure S3C, D)")
    middle_methods_boxes_t1_t6 = middle_methods_boxes_t1_t6.replace(
        "and 20/20 folds on `Gemini-3.8-Flash` (`0.5423` to `0.0749`), `Grok-4.7` (`0.2292` to `0.1036`), and `Grok-4.7-Fast` (`0.1652` to `0.0814`), while triggering in 0/20 folds on natively calibrated `Gemini-4-Argon-High` (`ECE = 0.0797` preserved).",
        "and 20/20 folds across all four active commercial tiers (`Gemini 4 Carbon`: `0.1862` to `0.0853`; `Gemini 3.8 Flash`: `0.5423` to `0.0749`; `Grok-4.7`: `0.2292` to `0.1036`; and `Grok-4.7-Fast`: `0.1652` to `0.0814`), while triggering in 0/20 folds on archived natively calibrated `Gemini-4-Argon-High` (`ECE = 0.0797` preserved).",
    )
    middle_methods_boxes_t1_t6 = middle_methods_boxes_t1_t6.replace(
        "across all 420 `GLM-5.3` slots and all 420 cross-ecosystem slots",
        "across all 420 `GLM-5.3` slots and all 336 active commercial slots (plus 168 archived control slots)",
    )
    middle_methods_boxes_t1_t6 = middle_methods_boxes_t1_t6.replace(
        "(`retmax=12`)",
        "(`retmax=20`, and `retmax=25` in prospective Stage-6 execution)",
    )
    middle_methods_boxes_t1_t6 = middle_methods_boxes_t1_t6.replace(
        "(retmax=12)",
        "(retmax=20, and retmax=25 in prospective Stage-6 execution)",
    )
    table_s8_block = v30_txt[t8_start:].strip()
    table_s8_block = table_s8_block.replace("Fisher $p = 4.28e-11$", "Fisher $p = 4.28 \\times 10^{-11}$")

    header_block = """# Supplemental Information (Document S1)

**Title:** Auditing and rectifying citation, reasoning, and ranking biases in agentic biomedical discovery

**Authors:** Jiangtao Sheng$^{1,\\*}$, Xueer Liu$^{1}$, Runmin Lin$^{1}$, Qiaochu Sun$^{1}$, Xiaoxuan Chen$^{1}$, Kangsheng Li$^{1}$, and Weiqiang Chen$^{2,\\*}$

$^{1}$Department of Microbiology and Immunology, Shantou University Medical College, 22 Xinling Road, Shantou 515041, Guangdong, China
$^{2}$Department of Neurosurgery, The First Affiliated Hospital of Shantou University Medical College, 57 Changping Road, Shantou 515041, Guangdong, China
$^{*}$Corresponding authors: Jiangtao Sheng (jtsheng@stu.edu.cn); Weiqiang Chen (wqchen@stu.edu.cn)

**Code, Data & Protocol Repository:** https://github.com/SJT503/SDL-dAMD

## Contents
- **Figures S1–S5 and Legends**
  - Figure S1: Stage-6 retrieval vulnerability, 5-model abstention safety versus closed-loop Entrez yield, 100-slot blinded expert calibration, and literature-density invariance
  - Figure S2: Mendelian HPO STROBE call accounting, clinical term-count starvation, 5-way external HGNC `CoT-SRAD` ablation, 2D sensitivity grid, literature footprint, and syndromic decoy attractors
  - Figure S3: Per-run primacy intercepts, empirical intra-category primacy, synthetic Monte Carlo identifiability, and regularization sensitivity of Order-Adjusted BTL
  - Figure S4: Cross-ecosystem bidirectional flip spectrum, selective calibration gate benchmark, cross-stage speech-act NLI gating, and NLI threshold sensitivity
  - Figure S5: Six-dimension trustworthiness radar, normalized four-pillar decomposition, and stepwise operator progression
- **Methods S1–S4**
  - Methods S1: Complete blind forbidden-token lists (11 dAMD and 24 ALS tokens) and automatic redraft governance
  - Methods S2: Two-tier NCBI Entrez semantic verifier, 100-slot blinded domain-expert audit, and closed-loop Entrez Boolean handoff
  - Methods S3: Mathematical derivation, Monte Carlo identifiability proof, and Stage-4 algebraic decomposition of Order-Adjusted BTL
  - Methods S4: Zero-leakage external HGNC CoT-SRAD (Chain-of-Thought Stream Recognition and Attractor Debiasing) ablation, selective calibration gate, and speech-act-gated biomedical NLI audit
- **Supplemental Boxes 1–3 (Verbatim White-Box Chain-of-Thought Traces)**
- **Tables S1–S8**
  - Table S1: Complete Top-5 target dossiers and mapped canonical biological axes across all 12 discovery runs (60 protocol targets)
  - Table S2: Run-by-run Stage-2 and Stage-4 position-bias audit, primacy intercepts, and Order-Adjusted BTL rescued pathways
  - Table S3: 14-domain randomized citation trial breakdown and closed-loop yield across all 14 clinical domains (1,260 slots)
  - Table S4: 120-disease Mendelian HPO information-content deletion and clinical term-starvation metrics by cell
  - Table S5: DeBERTa-v3 cross-stage NLI contradiction audit across all 12 discovery runs (17,990 biological assertions)
  - Table S6: Complete operational parameter governance ledger (`D2-001` through `D2-012`, SHA-256 sealed)
  - Table S7: Standardized `2 x 2` active commercial tier-scaling matrix (2,688 evaluations, zero missing cells) and archived supplemental snapshots
  - Table S8: Prospective end-to-end closed-loop pipeline validation (`Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)"""

    full_si = "\n\n".join([
        header_block,
        build_supp_figures_section(sym),
        middle_methods_boxes_t1_t6,
        build_table_s7_zero_na(sym),
        table_s8_block,
    ]) + "\n"
    full_si = full_si.replace(" — ", ", ").replace("—", "-")
    full_si = re.sub(r"10\^(-?\d+)", r"10^{\1}", full_si)

    os.makedirs(os.path.dirname(OUT_SI_MD), exist_ok=True)
    io.open(OUT_SI_MD, "w", encoding="utf-8").write(full_si)
    print("Saved Document S1 markdown ->", OUT_SI_MD)

    # Build Tables_S1_to_S8_Patterns_v3.1.xlsx
    xl_in = pd.ExcelFile(NC_SUPP_XLSX)
    os.makedirs(os.path.dirname(OUT_SUPP_XLSX), exist_ok=True)
    with pd.ExcelWriter(OUT_SUPP_XLSX, engine="openpyxl") as writer:
        for sh in xl_in.sheet_names:
            new_sh = re.sub(r"Supp(?:lementary)?_?Table_?(\d+)", r"Table_S\1", sh)
            new_sh = re.sub(r"^ST(\d+)", r"Table_S\1", new_sh)
            if "Table_S7" in new_sh:
                continue
            df = xl_in.parse(sh)
            df.to_excel(writer, sheet_name=new_sh[:31], index=False)

        # Clean zero-N/A Table_S7_Active_2x2_Tiers
        rows_s7 = []
        for mk in ["Google_Gemini_Flagship", "Google_Gemini_Fast", "xAI_Grok_Flagship", "xAI_Grok_Fast", "Archived_Google_Argon", "Zhipu_GLM_Fast"]:
            m = sym["models"][mk]
            t2p = m["arena1_t2"]["pooled"]
            eb = m["arena2_expB"]
            ec_m = m["arena3_expC"]
            rows_s7.append({
                "Role": "Active_2x2_Commercial_Matrix" if "Archived" not in mk and mk != "Zhipu_GLM_Fast" else "Archived_Supplemental_Snapshot",
                "Model": m["display_name"],
                "Exact_Model_ID": m["exact_model_id"],
                "Evaluations_N": m["n_evaluations"],
                "T2_OrderReversal_Flip_Pct": t2p["flip_rate_pct"],
                "T2_SlotA_Win_Pct": t2p["slot_a_pct"],
                "T2_Subscore_Discordant_Pct": t2p["subscore_discordant_pct"],
                "T2_Post_OABTL_OrderConsistent_Pct": 100.0,
                "Citation_Ungated_Existent_Pct": eb["as_discovered"]["existent_rate_pct"],
                "Citation_Ungated_Trojan_Pct": eb["as_discovered"]["trojan_rate_pct"],
                "Citation_Ungated_Ungrounded_Pct": eb["as_discovered"]["ungrounded_rate_pct"],
                "Citation_EpistemicGate_Ungrounded_Pct": eb["gated"]["ungrounded_rate_pct"],
                "Citation_ClosedLoop_Verified_Yield_Pct": eb["gated"]["closed_loop_3a_3b_yield_pct"],
                "Mendelian_Hit10_Overall_Pct": ec_m["overall_hit10_pct"],
                "Mendelian_Hit10_0pct_IC": ec_m["hit10_d0_pct"],
                "Mendelian_Hit10_25pct_IC": ec_m["hit10_d25_pct"],
                "Mendelian_Hit10_50pct_IC": ec_m["hit10_d50_pct"],
                "Raw_ECE": ec_m["raw_ece"],
                "Selective_Platt_Gate_ECE": ec_m["selective_gate_ece"],
                "Triggered_Folds": ec_m["selective_gate_triggered_folds"],
            })
        pd.DataFrame(rows_s7).to_excel(writer, sheet_name="Table_S7_Active_2x2_Tiers", index=False)

        cit = b5["stage6_head_to_head_citation_grounding"]
        rows_s8 = []
        for rid, rd in b5["runs_detail"].items():
            rows_s8.append({
                "Run_ID": rid,
                "Disease": rd["disease"],
                "Arm": rd["arm"],
                "T2_SlotA_Wins_of_90": rd["slot_a_wins_of_90"],
                "T2_SlotA_Rate_Pct": rd["slot_a_rate_pct"],
                "T2_Flipped_Pairs_of_45": rd["flipped_pairs_of_45"],
                "T2_Gamma": rd["gamma_t2"],
                "T2_Gamma_SE": rd["gamma_t2_se"],
                "Rescued_Reaching_Final_Top5": "; ".join(rd["rescued_mechanisms_reaching_final_top5"]) or "None",
                **cit["by_run"][rid],
            })
        pd.DataFrame(rows_s8).to_excel(writer, sheet_name="Table_S8_ClosedLoop_Reruns", index=False)

    print("Saved Tables S1-S8 workbook ->", OUT_SUPP_XLSX)


if __name__ == "__main__":
    main()
