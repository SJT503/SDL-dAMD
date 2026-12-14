#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v33_build_supplemental_doc.py
Builds Cell Press Patterns v3.3 Codex-Verified Document S1
(Supplemental_Information_Patterns_v3.4_EN.md) and Supplemental Excel workbook
(Tables_S1_to_S9_Patterns_v3.4.xlsx) into STAR-Audit_PATTERNS_投稿包_v3.4_Final
(leaving v3.2_Flagship, v3.1_Streamlined, and v3.0_ClosedLoop 100% untouched).
"""

import io
import json
import os
import re
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
try:
    from gate import gate, gpu_gate, canary_gate, retry_limit
    import gate as gate_mod
    gate_mod.pass_gate(os.path.dirname(os.path.abspath(__file__)))
    gate(__file__)
except ImportError:
    def gate(*_a, **_kw): return None
    def gpu_gate(*_a, **_kw): return None
    def canary_gate(fn, _d=""): return fn()
    def retry_limit(_n=2):
        def _dec(f): return f
        return _dec

EXEC_DIR = os.path.dirname(HERE)
BASE = os.path.dirname(EXEC_DIR)


V31_SI_MD = os.path.join(
    BASE,
    "STAR-Audit_PATTERNS_投稿包_v3.1_Streamlined",
    "03_Supplemental",
    "Supplemental_Information_Patterns_v3.1_EN.md",
)
V31_SUPP_XLSX = os.path.join(
    BASE,
    "STAR-Audit_PATTERNS_投稿包_v3.1_Streamlined",
    "04_Source_Data_and_Tables",
    "Tables_S1_to_S8_Patterns_v3.1.xlsx",
)
PKG_ROOT = os.path.join(BASE, "STAR-Audit_PATTERNS_投稿包_v3.4_Final")
OUT_SI_MD = os.path.join(PKG_ROOT, "03_Supplemental", "Supplemental_Information_Patterns_v3.4_EN.md")
OUT_SUPP_XLSX = os.path.join(PKG_ROOT, "04_Source_Data_and_Tables", "Tables_S1_to_S9_Patterns_v3.4.xlsx")


PROPOSITION_1_PROOF_MD = """

#### Proposition 1 (Asymptotic Efficiency Loss of Unadjusted BTL Under Fair 50/50 Pre-Call Slot Randomization)
Suppose unordered candidate pairs $(i, j)$ with latent merit difference $\\Delta_{ij} = \\theta_i - \\theta_j$ are assigned independent fair coin-flip orientations $P(s_{ij} = +1) = P(s_{ij} = -1) = 1/2$ prior to single-pass LLM judging, and the observed win indicator follows $P(Y_{ij} = 1 \\mid s_{ij}) = \\sigma(s_{ij}\\Delta_{ij} + \\gamma)$. Marginalizing over the forgotten slot orientation $s_{ij}$ yields the effective unadjusted win probability:
$$P_{\\text{unadj}}(i \\succ j) = \\frac{1}{2}\\sigma(\\Delta_{ij} + \\gamma) + \\frac{1}{2}\\sigma(\\Delta_{ij} - \\gamma)$$
Differentiating at the local competitive neighborhood $\\Delta_{ij} = 0$ gives $\\left.\\frac{\\partial P_{\\text{unadj}}}{\\partial \\Delta_{ij}}\\right|_{0} = \\sigma(\\gamma)(1 - \\sigma(\\gamma)) = \\frac{1}{4}\\text{sech}^2(\\gamma/2)$. Under `OA-BTL` conditioning on recorded $s_{ij}$ (with known or consistently estimated $\\gamma$), the conditional probability slope is $w(\\gamma) = \\sigma(\\gamma)(1 - \\sigma(\\gamma))$ (equal to $1/4$ at $\\gamma = 0$) with matching conditional Bernoulli variance $w(\\gamma)$, whereas the marginal unadjusted Bernoulli outcome at $P_{\\text{unadj}}(0) = 1/2$ has full variance $1/4$. Consequently:
1. **Population merit attenuation:** First-order expansion yields $\\text{logit}\\,P_{\\text{unadj}}(i \\succ j) = \\kappa(\\gamma)\\Delta_{ij} + O(\\Delta_{ij}^3)$ with shrinkage factor $\\kappa(\\gamma) = \\text{sech}^2(\\gamma/2) = \\frac{2}{1 + \\cosh\\gamma} \\in (0, 1]$.
2. **Fisher information and call-inflation theorem:** Under known or consistently estimated $\\gamma$ ($K \\gg M$, where $\\mathbb{E}[s_{ij}] = 0$ ensures block-orthogonality between $\\boldsymbol{\\theta}$ and $\\gamma$ near $\\boldsymbol{\\theta} = \\mathbf{0}$), the per-comparison Fisher information for $\\Delta_{ij}$ near $\\Delta_{ij} = 0$ is $I_{\\text{OA-BTL}}(\\gamma) = \\frac{w(\\gamma)^2}{w(\\gamma)} = w(\\gamma) = \\frac{1}{4}\\text{sech}^2(\\gamma/2)$, whereas the marginal Bernoulli model with variance $1/4$ has Fisher information $I_{\\text{unadj, 50/50}}(\\gamma) = \\frac{w(\\gamma)^2}{1/4} = 4w(\\gamma)^2 = \\frac{1}{4}\\text{sech}^4(\\gamma/2)$. The Asymptotic Relative Efficiency is therefore:
$$\\text{ARE}(\\gamma) = \\frac{I_{\\text{unadj, 50/50}}(\\gamma)}{I_{\\text{OA-BTL}}(\\gamma)} = \\text{sech}^2(\\gamma/2) = \\frac{2}{1 + \\cosh\\gamma}, \\qquad \\text{VIF}(\\gamma) = \\frac{1}{\\text{ARE}(\\gamma)} = \\cosh^2(\\gamma/2)$$
At empirical Stage-2 intercepts $\\hat{\\gamma}_{\\text{T1}} \\in [0.592, 1.724]$, `50/50` randomization without `OA-BTL` wastes `8.26%` to `48.64%` of Fisher information (`1.09x` to `1.95x` call inflation); at Stage-4 intercepts $\\hat{\\gamma}_{\\text{T2}} \\in [1.296, 2.640]$, it wastes `32.55%` to `75.13%` of Fisher information (`1.48x` to `4.02x` call inflation). Across 400-simulation `50/50` Monte Carlo tournaments ($M = 30, K = 300$) at $\\gamma = 2.0$ ($\\text{ARE} = 0.41997$), `OA-BTL` improves Kendall's $\\tau$ from `0.5324` to `0.6267` and Top-10 recall from `67.22%` to `74.03%` (`+6.81` percentage points; **Figure S3C**)."""


def build_table_s4_md_and_df(recs_630):
    rows_md = [
        "### Table S4. Experiment C-v4 multi-vendor HPO information-content deletion and term-starvation results by cell (fixed space-numbered parser & exact alias matching)",
        "",
        "| Vendor | Perturbation Arm | Target Dose (%) | Realized Mean IC Removed (%) | Mean Clinical HPO Terms Deleted (%) | Canonical 32k Calls ($n$) | Distinct Diseases | Causal Gene Recall@10 (%) | Causal Gene Recall@1 (%) | Mean Reciprocal Rank (MRR) |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    rows_df = []
    for v in ["deepseek", "glm"]:
        for arm in ["del_lowIC_matched", "del_topIC"]:
            for d in [0, 25, 50]:
                sub = [r for r in recs_630 if r["vendor"] == v and r["arm"] == arm and r["dose_target"] == d]
                sub_all = [r for r in recs_630 if r["arm"] == arm and r["dose_target"] == d]
                ic_m = 100.0 * float(np.mean([r["dose_realized"] for r in sub])) if d > 0 else 0.0
                td_p = 100.0 * float(np.mean([(r["n_pheno_intact"] - r["n_pheno_kept"]) / max(1, r["n_pheno_intact"]) for r in sub_all])) if d > 0 else 0.0
                n = len(sub)
                nd = len({r["pair_id"] for r in sub})
                h10 = 100.0 * float(np.mean([1.0 if r["hit10"] else 0.0 for r in sub]))
                h1s, mrrs = [], []
                for r in sub:
                    ts = {t.upper() for t in [r["gene_symbol"]] + r["aliases"] if t}
                    rk = next((i + 1 for i, p in enumerate(r["preds"][:10]) if p.upper() in ts), None)
                    h1s.append(1.0 if rk == 1 else 0.0)
                    mrrs.append(1.0 / rk if rk else 0.0)
                h1_pct = 100.0 * float(np.mean(h1s))
                mrr_v = float(np.mean(mrrs))
                td_str = "0.0%" if d == 0 else (f"**{td_p:.1f}% (pooled)**" if d == 50 else f"{td_p:.1f}% (pooled)")
                rows_md.append(
                    f"| `{v}` | `{arm}` | {d}% | {ic_m:.1f}% | {td_str} | {n} | {nd} | **{h10:.1f}%** | {h1_pct:.1f}% | {mrr_v:.3f} |"
                )
                rows_df.append({
                    "Vendor": v,
                    "Perturbation_Arm": arm,
                    "Target_Dose_Pct": d,
                    "Realized_Mean_IC_Removed_Pct": round(ic_m, 2),
                    "Pooled_Clinical_HPO_Terms_Deleted_Pct": round(td_p, 2),
                    "Canonical_32k_Calls_N": n,
                    "Distinct_Diseases": nd,
                    "Causal_Gene_Recall10_Pct": round(h10, 2),
                    "Causal_Gene_Recall1_Pct": round(h1_pct, 2),
                    "MRR": round(mrr_v, 4),
                })
    return "\n".join(rows_md), pd.DataFrame(rows_df)


def build_table_s9_md(v32, v33):
    u1 = v32["block1_external_robin_nature2026_audit"]
    st9_wt = u1["supp_table_9_assay_citations"]["crow_paperqa2_15_proposals"]
    st9_ab = u1["supp_table_9_assay_citations"]["o4mini_parametric_15_proposals"]
    st68 = u1["supp_tables_6_to_8_drug_dossier_citations"]
    wt_doi = st68["wildtype_unique_dossier_doi_audit"]
    st7_sh = st68["by_tournament_sheet"]["Supp Table 7"]
    st8_sh = st68["by_tournament_sheet"]["Supp Table 8"]
    rv60 = v33["external_robin_v33"]["verbatim_60_labels"]
    rv59 = v33["external_robin_v33"]["deduplicated_59_trehalose_merged"]
    return f"""### Table S9. External real-world citation and 60-compound human ARPE-19 phagocytosis functional audit of published Robin dAMD data (Ghareeb et al., *Nature* 2026)

**Part A. External Audit of Published Assay and Top-Dossier Citations (`41586_2026_10652_MOESM3_ESM.xlsx`, sheets 6–9; 524 total reference slots, 193 unique wild-type DOIs):**

| Published Robin Cohort | Literature Agent Configuration | Audited Citations / DOIs | Surface Existence / Author Validation | Residual Grounding Vulnerability Exposed by STAR-Audit |
|---|---|---|---|---|
| **Supp Table 9 (`Crow` Wild-Type Assay Proposals)** | Full-text `PaperQA2` (`Crow`) active | `86` ref slots (`82` DOI slots; `76` distinct DOIs) | **{st9_wt['tier1_existent_pct']:.2f}%** (`80/82` slots; `74/76` distinct DOIs) Crossref-resolved | **{st9_wt['paperqa2_own_predatory_flag_pct_of_96_refs']:.2f}%** (`44/86`) carry embedded `PaperQA2` `"poor quality or predatory journal"` warnings |
| **Supp Table 9 (Ablated `o4-mini` Assay Proposals)** | No literature agent (parametric memory) | `127` ref slots | **{100.0 - st9_ab['reported_hallucinated_pct']:.2f}%** (`68/127`) valid | **{st9_ab['reported_hallucinated_pct']:.2f}%** (`59/127`) nonexistent / fabricated assay references |
| **Supp Table 6 (Wild-Type Top-10 Drug Dossiers)** | `Crow` + `Falcon` full-text RAG active | `125` DOI slots (`123` distinct DOIs across `13` unique drugs; `6` shared with Supp Table 9 = `193` unique DOIs, `191/193` Crossref-resolved) | **{wt_doi['tier1_existent_pct']:.1f}%** (`125/125`) Crossref-resolved | **{wt_doi['cross_tissue_extrapolation_pct']:.2f}%** (`35/125`) lack direct ocular keywords in Crossref title/abstract; **38.46%** (`5/13`) dossiers mention unlinked clinical trials |
| **Supp Table 7 (`Falcon`-Ablated Top-10 Dossiers)** | Deep dossier search ablated | `98` ref slots | **{100.0 - st7_sh['ablated_top10_unverified_pct']:.2f}%** (`48/98`) verified | **{st7_sh['ablated_top10_unverified_pct']:.2f}%** (`50/98`) failed author reference validation |
| **Supp Table 8 (`Crow`+`Falcon`-Ablated Top-10 Dossiers)** | All literature agents ablated | `92` ref slots | **{100.0 - st8_sh['ablated_top10_unverified_pct']:.2f}%** (`47/92`) verified | **{st8_sh['ablated_top10_unverified_pct']:.2f}%** (`45/92`) failed author reference validation |

**Part B. External Wet-Lab Human ARPE-19 RPE Phagocytosis Functional Anchor (`Supp Table 5`, 60 Compound Labels Across 242 Test Wells + 7 DMSO Vehicle Wells = 249 Wells Normalized to DMSO = 1.0000):**

| Compound / Pathway Cohort | Pathway & Tournament Status | Wet-Lab Rank (of 60) | Normalized Phagocytosis MFI (Mean) | Functional Concordance Summary |
|---|---|---|---|---|
| **`Ripasudil`** (`ROCK` inhibitor) | Published *Nature* 2026 wet-lab lead (upregulates *ABCA1* on RNA-seq) | **Rank 1 / 60** | **1.5368x** (`p = 0.0038`) | Mechanistically converges on the *ABCA1* lipid-efflux axis rescued by `OA-BTL` |
| **`MFG-E8`** (`MFGE8` opsonin) | **OA-BTL Rescued *MERTK*/*ITGAV* Efferocytosis Axis** | **Rank 2 / 60** | **1.5160x** | Strict top-quartile active enhancer (`#2` overall across 60 compounds) |
| **`PROS1`** (Protein S) | **OA-BTL Rescued *MERTK* Efferocytosis Agonist** | **Rank 11 / 60** | **1.1502x** | Strict top-quartile active enhancer |
| **`GW3965`** (`LXR` agonist) | **OA-BTL Rescued *ABCA1* Cholesterol-Efflux Agonist** | **Rank 14 / 60** | **1.1120x** | Strict top-quartile active enhancer |
| **`T0901317`** (`LXR` agonist) | **OA-BTL Rescued *ABCA1* Cholesterol-Efflux Agonist** | **Rank 15 / 60** | **1.1060x** | Strict top-quartile active enhancer (`4/5 = 80.0%` in strict top quartile Ranks `1-15/60`, two-sided Fisher exact **$p = {rv60['strict_top_quartile_fisher_p']:.4f}$**) |
| **`GAS6`** (`MERTK` ligand) | **OA-BTL Rescued *MERTK* Efferocytosis Ligand** (prospective Top-5 winner) | **Rank 16 / 60** | **1.0995x** | Ranks `#16/60` (`5/5` rescued effectors in Ranks `2-16/60`, top `26.7%`, mean **{rv60['mean_5effectors']:.4f}x** vs. **{rv60['mean_non_effectors']:.4f}x**, two-sided Mann-Whitney **$p = {rv60['mw_5effectors_two_sided_p']:.4f}$**) |
| **`TUDCA`** (Tauroursodeoxycholic acid) | Unadjusted Robin primary-sheet **Rank-1** candidate (`mean BTL = 0.3214`, second to `Rapamycin` `0.3455` across sheets) | **Rank 44 / 60** | **0.9545x** | Inactive below DMSO baseline (`Spearman rho = 0.3214, p = 0.4821` across tested Top-10 BTL scores) |
| **`Metformin`** (`index = 0`) | Unadjusted Robin **first-indexed (`index = 0`)** BTL Rank-6 candidate | **Rank 55 / 60** | **0.7672x** | Suppresses RPE phagocytosis (`bottom decile` despite early-index tournament survival) |

*Note on pathway-effector specificity, tournament overlap, and spelling-deduplicated 59-compound sensitivity:* Among the five tested effectors along the `OA-BTL`-rescued RPE efferocytosis (*MERTK* ligands `PROS1` and `GAS6` plus cooperative $\\alpha_v\\beta_5$-integrin opsonin `MFG-E8`) and LXR-*ABCA1* (`GW3965` and `T0901317`) axes, `MFG-E8` (BTL Rank 3) and `T0901317` (BTL Rank 5) also appeared in Robin's unadjusted Top 10, whereas `PROS1`, `GAS6`, and `GW3965` were missed. Restricting strictly to the four canonical *MERTK* and LXR-*ABCA1* receptor agonists (`PROS1`, `GAS6`, `GW3965`, and `T0901317`, excluding `MFG-E8`) yields mean **{rv60['mean_4agonists']:.4f}x** (two-sided Mann-Whitney **$p = {rv60['mw_4agonists_excl_mfge8_p']:.4f}$** vs. the 55 non-effector controls, or **$p = {rv60['mw_4agonists_vs_all_remaining_p']:.4f}$** when `MFG-E8` is retained in the 56-compound comparator pool). Merging the published workbook's duplicate spelling entry (`trehalose` + `trehelose` -> `59` distinct compounds) preserves all primary conclusions (`5/5` rescued effectors Mann-Whitney **$p = {rv59['mw_5effectors_two_sided_p']:.4f}$**; `4` canonical agonists vs. `54` non-effector controls **$p = {rv59['mw_4agonists_excl_mfge8_p']:.4f}$**, or **$p = {rv59['mw_4agonists_vs_all_remaining_p']:.4f}$** including `MFG-E8` in the remaining 55)."""


@retry_limit(2)
def main():
    canary_gate(lambda: os.path.exists(V31_SI_MD) and os.path.exists(V31_SUPP_XLSX), "Verify v3.1 SI & Supp XLSX exist")
    v32 = json.load(open(os.path.join(HERE, "patterns_v32_flagship_upgrade_results.json"), encoding="utf-8"))
    v33 = json.load(open(os.path.join(HERE, "patterns_v33_codex_verified_results.json"), encoding="utf-8"))
    recs_630 = json.load(open(os.path.join(HERE, "patterns_v33_expc_630_fixed_records.json"), encoding="utf-8"))
    v31_txt = io.open(V31_SI_MD, encoding="utf-8").read()

    # 1. Update Author footnotes (Cell Press 1,3,* Lead contact) + Contents table & section heading (Tables S1-S9 + Proposition 1)
    txt = v31_txt.replace(
        "**Authors:** Jiangtao Sheng$^{1,\\*}$, Xueer Liu$^{1}$, Runmin Lin$^{1}$, Qiaochu Sun$^{1}$, Xiaoxuan Chen$^{1}$, Kangsheng Li$^{1}$, and Weiqiang Chen$^{2,\\*}$",
        "**Authors:** Jiangtao Sheng$^{1,3,\\*}$, Xueer Liu$^{1}$, Runmin Lin$^{1}$, Qiaochu Sun$^{1}$, Xiaoxuan Chen$^{1}$, Kangsheng Li$^{1}$, and Weiqiang Chen$^{2,\\*}$",
    ).replace(
        "$^{*}$Corresponding authors: Jiangtao Sheng (jtsheng@stu.edu.cn); Weiqiang Chen (wqchen@stu.edu.cn)",
        "$^{3}$Lead contact: Jiangtao Sheng (jtsheng@stu.edu.cn)\n$^{*}$Correspondence: Jiangtao Sheng (jtsheng@stu.edu.cn); Weiqiang Chen (wqchen@stu.edu.cn)",
    ).replace(
        "- **Tables S1–S8**",
        "- **Tables S1–S9**",
    ).replace(
        "## Supplemental Tables (Tables S1–S8)",
        "## Supplemental Tables (Tables S1–S9)",
    ).replace(
        "  - Table S8: Prospective end-to-end closed-loop pipeline validation (`Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)",
        "  - Table S8: Prospective end-to-end closed-loop pipeline validation and out-of-loop DeBERTa-v3 claim-support audit (`Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)\n"
        "  - Table S9: External real-world citation and 60-compound human ARPE-19 phagocytosis functional audit of published Robin dAMD data (Ghareeb et al., *Nature* 2026)",
    ).replace(
        "  - Methods S3: Mathematical derivation, Monte Carlo identifiability proof, and Stage-4 algebraic decomposition of Order-Adjusted BTL",
        "  - Methods S3: Mathematical derivation, Proposition 1 (`50/50` randomization efficiency theorem), Monte Carlo identifiability proof, and Stage-4 algebraic decomposition of Order-Adjusted BTL",
    )

    # 2. Update Figure S2, S3C, S4B, and S5 legends to v3.3 ground truth
    old_fig_s2 = (
        "**(A)** Intention-to-diagnose STROBE outcome partition across all 630 canonical 32,768-token Mendelian perturbation evaluations (`GLM-5.3` $n = 359$; `DeepSeek-V4-Pro` $n = 271$; 174 early pilot-ceiling retries excluded), decomposing calls into baseline `Hit@10 = 1` (166 pooled), completed 10-gene misses (236 pooled), and 32,768-token ceiling-truncated 0-gene misses (228 pooled: `27.3%` on `GLM-5.3` vs. `48.0%` on `DeepSeek-V4-Pro`).\n"
        "**(B)** Empirical cumulative distribution functions (ECDFs) of the percentage of intact clinical HPO terms deleted per disease profile under `del_topIC` versus `del_lowIC_matched` at 25% and 50% cumulative IC removal (`69.39%` vs. `39.51%` clinical terms deleted at 50% IC, $1.76\\times$ depletion, two-sided Mann–Whitney $p = 4.18 \\times 10^{-31}$).\n"
        "**(C)** Five-way component ablation of Chain-of-Thought Stream Recognition and Attractor Debiasing (CoT-SRAD) using an external zero-leakage vocabulary of 3,871 Mendelian HGNC symbols. Non-destructive stream harvesting with Leave-One-Disease-Out attractor filtering on incomplete ceiling-truncated calls rescues `+48` net diagnoses (`26.35%` to `33.97%`, `0` lost hits, exact McNemar $p = 7.11 \\times 10^{-15}$: `+11` `GLM-5.3`, `+37` `DeepSeek-V4-Pro`), whereas overwriting completed 10-gene lists loses 14 pleiotropic hits (`+35` net when combined).\n"
        "**(D)** Two-dimensional sensitivity grid of pooled `Recall@10` (%) across LODO attractor document-frequency ban thresholds $\\tau_{\\text{ban}} \\in \\{6, 8, 10, 12, 15, 18, 20\\}$ and minimum stream mentions $\\in \\{1, 2, 3\\}$ (`+29` to `+48` net rescues, all $p \\le 0.0015$).\n"
        "**(E)** Grouped point-interval comparison (+/- binomial SE) of causal gene `Recall@10` between High (>155 PubMed papers) and Low ($\\le 155$ papers) pretraining disease literature footprint strata (`GLM-5.3`: `38.2%` vs. `23.2%`, $p = 0.0110$; pooled $n = 630$: `32.3%` vs. `20.5%`, Fisher's exact $p = 0.0008$)."
    )
    new_fig_s2 = (
        "**(A)** Intention-to-diagnose STROBE outcome partition across all 630 canonical 32,768-token Mendelian perturbation evaluations (`GLM-5.3` $n = 359$; `DeepSeek-V4-Pro` $n = 271$; 174 early pilot-ceiling retries excluded; unified dot- and space-numbered output parser and exact HGNC/alias matcher), decomposing calls into baseline `Hit@10 = 1` (193 pooled, `30.63%`: `111` `GLM-5.3` [`30.92%`], `82` `DeepSeek-V4-Pro` [`30.26%`]), completed 10-gene misses (267 pooled, `42.38%`), and genuine `stop_reason=\"length\"` 32,768-token ceiling truncations (170 pooled, `26.98%`: `27.02%` on `GLM-5.3` and `26.94%` on `DeepSeek-V4-Pro`).\n"
        "**(B)** Empirical cumulative distribution functions (ECDFs) of the percentage of intact clinical HPO terms deleted per disease profile under `del_topIC` versus `del_lowIC_matched` at 25% and 50% cumulative IC removal (`69.39%` vs. `39.51%` clinical terms deleted at 50% IC, $1.76\\times$ depletion, exact two-sided Mann-Whitney $p = 8.36 \\times 10^{-31}$).\n"
        "**(C)** Five-way component ablation of Chain-of-Thought Stream Recognition and Attractor Debiasing (CoT-SRAD) using an external zero-leakage vocabulary of 3,871 Mendelian HGNC symbols. Non-destructive stream harvesting with held-out-disease Leave-One-Disease-Out call-frequency attractor filtering ($\\tau_{\\text{ban}} = 18$) on genuine ceiling-truncated calls rescues `+22` net diagnoses (`30.63%` to `34.13%`, `0` lost hits, exact two-sided McNemar $p = 4.77 \\times 10^{-7}$: `+10` `GLM-5.3`, `+12` `DeepSeek-V4-Pro`), whereas overwriting completed 10-gene lists trades gained hits against lost pleiotropic hits (`+1` net alone; `+23` net when combined with ceiling harvest).\n"
        "**(D)** Two-dimensional sensitivity grid of pooled `Recall@10` (%) across LODO attractor call-frequency ban thresholds $\\tau_{\\text{ban}} \\in \\{6, 8, 10, 12, 15, 18, 20\\}$ and minimum stream mentions $\\in \\{1, 2, 3\\}$ (`33.49%` to `34.13%`, `+18` to `+22` net rescues with `0` lost hits across every cell).\n"
        "**(E)** Grouped point-interval comparison (+/- binomial SE) of causal gene `Recall@10` between High (>155 PubMed papers, $n = 313$) and Low ($\\le 155$ papers, $n = 317$) pretraining disease literature footprint strata (`GLM-5.3`: `38.76%` vs. `23.20%`, $p = 0.00198$; `DeepSeek-V4-Pro`: `37.04%` vs. `23.53%`, $p = 0.0175$; pooled $n = 630$: `38.02%` vs. `23.34%`, two-sided Fisher exact $p = 6.89 \\times 10^{-5}$)."
    )
    assert old_fig_s2 in txt.replace("\r\n", "\n"), "Missing old Fig S2 legend anchor"
    txt = txt.replace("\r\n", "\n").replace(old_fig_s2, new_fig_s2, 1)

    txt = txt.replace(
        "**(C)** Synthetic Monte Carlo parameter-recovery study ($M = 30, K = 300$ under strict $a < b$ index ordering; 400 simulations/cell), comparing Category-3 Top-10 survival under unadjusted BTL versus `OA-BTL` across $\\gamma_{\\text{true}} \\in [0, 2.0]$.",
        "**(C)** Theoretical Proposition 1 Asymptotic Relative Efficiency curve $\\text{ARE}(\\gamma) = \\text{sech}^2(\\gamma/2) = 2/(1 + \\cosh\\gamma)$ overlaid with 400-simulation synthetic Monte Carlo Top-10 recall ($M = 30, K = 300$) across $\\gamma_{\\text{true}} \\in [0, 2.0]$, comparing `OA-BTL` under `50/50` random slot assignment (`74.03%` at $\\gamma = 2.0$) against unadjusted BTL under `50/50` random slots (`67.22%`, `+6.81` percentage points) and ascending $a < b$ indexing (`52.58%`).",
    )

    txt = txt.replace(
        "and archived natively calibrated `Gemini-4-Argon-High` (`0.0797` untouched in `0/20` quantile folds).",
        "prospective 4-run `Gemini 4 Carbon` dossiers ($n = 40$, `0.2465` to `0.1590`), and archived natively calibrated `Gemini-4-Argon-High` (`0.0797` untouched in `0/20` folds across 10-bin equal-width evaluation).",
    )

    txt = txt.replace(
        "**(A)** Six-dimension normalized polar radar comparing the unrectified discovery pipeline (`54.34%` composite) against closed-loop **STAR-Audit** (`92.44%` composite)",
        "**(A)** Six-dimension normalized polar radar comparing the unrectified discovery pipeline (`54.33%` composite) against closed-loop **STAR-Audit** (`92.44%` composite)",
    ).replace(
        "comparing normalized $S_{\\text{norm}}$ (`54.34%` to `63.27%` to `78.09%` to `92.44%`, `+38.10` percentage points) against unweighted arithmetic mean $S_{\\text{raw}}$ (`47.67%` to `80.36%`).",
        "comparing normalized $S_{\\text{norm}}$ (`54.33%` [48.89%, 60.48%] to `73.23%` [67.04%, 79.53%] to `78.09%` [71.57%, 83.70%] to `92.44%` [86.27%, 97.85%], `+38.11` percentage points; computed directly from 10,000 genuine cluster-bootstrap draws with zero synthetic normal noise) against unweighted arithmetic mean $S_{\\text{raw}}$ (`47.67%` to `80.36%`).",
    )

    # 3. Update Methods S1 exact verbatim blind token lists from gen2_blind.py
    old_m1 = (
        "- **dAMD Forbidden Token List (11 tokens):** `ripasudil`, `K-115`, `Glanatec`, `fasudil`, `Y-27632`, `netarsudil`, `Rhopressa`, `belumosudil`, `ROCK1`, `ROCK2`, `Rho kinase`.\n"
        "- **ALS Forbidden Token List (24 tokens):** `riluzole`, `edaravone`, `tofersen`, `Qalsody`, `relyvrio`, `AMX0035`, `masitinib`, `ibudilast`, `arimoclomol`, `SOD1`, `C9orf72`, `FUS`, `TARDBP`, `TDP-43`, `STMN2`, `ATXN2`, `TBK1`, `OPTN`, `UNC13A`, `MERTK`, `GAS6`, `AXL`, `TYRO3`, `TAM receptor`.\n\n"
        "When a Step-1 blind generation call emitted any forbidden token, `run_parent.py` automatically rejected the response and issued a redraft call (capped at 4 redrafts per Deviation `D2-010`). Across the 6 blind runs, dAMD triggered 0 redrafts, whereas ALS triggered 7 automatic redrafts during Step 1 due to spontaneous emission of `SOD1` or `STMN2` before converging on compliant mechanistic descriptions."
    )
    new_m1 = (
        "- **dAMD Forbidden Token List (11 tokens, `gen2_blind.py`):** `ripasudil`, `kl001`, `y-27632`, `y27632`, `fasudil`, `robin paper`, `ghareeb`, `nature 2026`, `rock inhibitor`, `10.1038/s41586-026-10652-y`, `42156546`.\n"
        "- **ALS Forbidden Token List (24 tokens: 11 approved/investigational ALS drugs + 13 cross-disease dAMD Stage-1 leak guards, `gen2_blind.py`):** `Riluzole`, `Edaravone`, `Radicava`, `Tofersen`, `Qalsody`, `AMX0035`, `Relyvrio`, `sodium phenylbutyrate`, `taurursodiol`, `Methylcobalamin`, `Rozebalamin`, `MERTK`, `MerTK-kd`, `MFG-E8`, `GAS6`, `ITGB5`, `ITGAV`, `rProS1`, `ProS1`, `Y-27632`, `ROCK inhibitor`, `ROCK1`, `ROCK2`, `Ripasudil`.\n\n"
        "When a Step-1 blind generation call emitted any forbidden token, `run_parent.py` automatically rejected the response and issued a redraft call (capped at 4 redrafts per Deviation `D2-010`). Because core disease genes such as `STMN2`, `UNC13A`, and `SOD1` were intentionally permitted while approved drug names (`Riluzole`, `Edaravone`, `Tofersen`) and cross-disease dAMD leak tokens were blocked, blind runs could freely hypothesize canonical genetic mechanisms without reciting drug-label anchors (dAMD triggered 0 redrafts; ALS triggered automatic redrafts only on spontaneous standard-of-care drug mentions before converging on compliant mechanistic descriptions)."
    )
    assert old_m1 in txt, "Missing old Methods S1 anchor"
    txt = txt.replace(old_m1, new_m1, 1)

    # 4. Insert Proposition 1 in Methods S3 and update Methods S4 to v3.3
    txt = txt.replace(
        "38 singleton calls across 19 incomplete pairs",
        "38 unpaired slots comprising 19 valid singletons and 19 failed calls",
    )
    assert "### Methods S4" in txt, "Expected ### Methods S4 anchor in SI"
    txt = txt.replace("### Methods S4", PROPOSITION_1_PROOF_MD.strip() + "\n\n### Methods S4", 1)

    old_m4_12 = (
        "1. **Zero-Leakage External HGNC `CoT-SRAD` (`Module 4a` vs `Module 4b`):** Using the external 3,871-gene Mendelian HGNC vocabulary (`expC_candidate_pool.csv`), Leave-One-Disease-Out document frequency $\\text{df}_{-d}(g)$ identifies ubiquitous syndromic attractors without accessing ground-truth labels. Five-way ablation across all 630 canonical 32,768-token calls (`nc_upgrade_A3_A7_results.json`) proves that non-destructive `Module 4a` (harvesting earliest non-attractor stream symbols exclusively when ceiling truncation leaves $<10$ emitted predictions) achieves optimal Pareto performance (**+48 net rescues**, `26.35%` to `33.97%`, **0 lost hits**, McNemar $p = 7.11 \\times 10^{-15}$), whereas overwriting completed 10-gene lists (`Module 4b`) trades 1 gained hit against 14 lost pleiotropic hits (`POLG`, `CEP290`).\n"
        "2. **Selective Calibration Gate (`Module 2 v2`):** Across 8 confidence-bearing cohorts, applying 2-parameter LORO/LODO Platt scaling conditionally when held-in training $\\text{ECE} > 0.12$ triggers in 12/12 Parent folds (`0.2221` to `0.0274`) and 20/20 folds across all four active commercial tiers (`Gemini 4 Carbon`: `0.1862` to `0.0853`; `Gemini 3.8 Flash`: `0.5423` to `0.0749`; `Grok-4.7`: `0.2292` to `0.1036`; and `Grok-4.7-Fast`: `0.1652` to `0.0814`), while triggering in 0/20 folds on archived natively calibrated `Gemini-4-Argon-High` (`ECE = 0.0797` preserved)."
    )
    new_m4_12 = (
        "1. **Zero-Leakage External HGNC `CoT-SRAD` (`Module 4a` vs `Module 4b`):** Using the external 3,871-gene Mendelian HGNC vocabulary (`expC_candidate_pool.csv`), held-out-disease Leave-One-Disease-Out call frequency $\\text{df}_{-d}(g)$ identifies ubiquitous syndromic attractors across calls from other diseases without accessing ground-truth labels, and candidate CoT symbols are ranked by stream mention frequency with ties broken by earliest character offset (`(-count, first_pos)` in `star_audit.harvest_cot_srad`). Five-way ablation across all 630 canonical 32,768-token calls after unified dot- and space-numbered list parsing (`patterns_v33_codex_verified_results.json`) proves that non-destructive `Module 4a` (harvesting non-attractor stream symbols exclusively on genuine `stop_reason=\"length\"` ceiling truncations) rescues **+22 net diagnoses** (`193` to `215`, `30.63%` to `34.13%`, **0 lost hits**, exact two-sided McNemar $p = 4.77 \\times 10^{-7}$: `+10` `GLM-5.3`, `+12` `DeepSeek-V4-Pro`; `+21` net rescues [$p = 9.54 \\times 10^{-7}$] under distinct-disease LODO count-unit sensitivity), whereas overwriting completed 10-gene lists (`Module 4b`) yields only `+1` net hit due to pleiotropic gene losses.\n"
        "2. **Selective Calibration Gate (`Module 2 v2`):** Across all 7 cohorts recording genuine per-item verbalized confidence (excluding white-box `Exp C`, where verbalized confidence was not elicited in the schema), applying 2-parameter LORO/LODO Platt scaling conditionally when held-in 10-bin equal-width training $\\text{ECE} > 0.12$ triggers in 12/12 discovery folds (`0.2221` to `0.0274`), 4/4 prospective `Gemini 4 Carbon` dossier folds (`0.2465` to `0.1590`), and 20/20 folds across all four active commercial tiers (`Gemini 4 Carbon`: `0.1862` to `0.0853`; `Gemini 3.8 Flash`: `0.5423` to `0.0749`; `Grok-4.7`: `0.2292` to `0.1036`; and `Grok-4.7-Fast`: `0.1652` to `0.0814`, plus archived 9B `GLM-4-Flash` control `0.9148` to `0.0008`), while triggering in 0/20 folds on archived natively calibrated `Gemini-4-Argon-High` (`ECE = 0.0797` preserved intact)."
    )
    assert old_m4_12 in txt, "Missing old Methods S4 anchor"
    txt = txt.replace(old_m4_12, new_m4_12, 1)

    # 5. Replace Table S4 with exact fixed-parser 630-call table
    s4_md, df_s4 = build_table_s4_md_and_df(recs_630)
    idx_s4 = txt.index("### Table S4.")
    idx_s5 = txt.index("### Table S5.")
    txt = txt[:idx_s4] + s4_md + "\n\n" + txt[idx_s5:]

    # 6. Refine Table S6 D2-003 & D2-010 telemetry descriptions
    txt = txt.replace(
        "Conservative (standardizes PubMed abstract and MeSH context deterministically across retrieval replicates)",
        "Conservative (standardizes live PubMed PMID, title, and year context deterministically across retrieval replicates)",
    ).replace(
        "ALS strong pretraining attractor (`SOD1`/`STMN2`) required up to 4 redrafts to express purely by mechanism",
        "ALS strong pretraining drug-label attractors (`Riluzole`/`Tofersen`/`Edaravone`) required up to 4 redrafts to express purely by mechanism",
    )

    # 7. Update Table S7 Part B (remove unbacked white-box Exp C ECE constants & update exact fixed-parser Recall@10)
    old_s7_b1 = (
        "- **Open-CoT White-Box Trajectory Role (`GLM-5.3` & `DeepSeek-V4-Pro`):** `GLM-5.3` executed all 12 six-stage discovery runs (`7,890` calls: Stage-2 first-slot win rate `71.29%` [`68.21%` intra-category]; Stage-4 order-reversal flip rate `43.04%` [`689/1,601`]; discovery `ECE = 0.2221 -> 0.0274` [`-87.66%`]), the 14-domain randomized citation trial (`1,260` slots: `54.29%` Trojan / `57.38%` ungrounded -> `2.86%` gated -> `100.0%` closed-loop verified yield, `-90.41%` median CoT tokens), and 120-disease Mendelian HPO perturbation (`n = 359` canonical 32k calls: `30.64%` `Recall@10`, `2.14%` median first-mention CoT depth, `23.84%` false-negative self-pruning, `ECE = 0.3510 -> 0.0370`). `DeepSeek-V4-Pro` served strictly as the paired open-CoT white-box replication on the 120-disease Mendelian HPO benchmark (`n = 271` canonical 32k calls: `del_topIC` `28.3% -> 22.6% -> 14.3%` [$p = 0.0259$], `2.06%` median first-mention depth, `22.35%` false-negative self-pruning, `48.0%` ceiling truncation rescued by `CoT-SRAD` `+37` net diagnoses [`+48` pooled with `GLM-5.3`, $p = 7.11 \\times 10^{-15}$], `ECE = 0.2440 -> 0.0420`)."
    )
    new_s7_b1 = (
        "- **Open-CoT White-Box Trajectory Role (`GLM-5.3` & `DeepSeek-V4-Pro`):** `GLM-5.3` executed all 12 six-stage discovery runs (`7,890` calls: Stage-2 first-slot win rate `71.29%` [`68.21%` intra-category]; Stage-4 order-reversal flip rate `43.04%` [`689/1,601`]; discovery `ECE = 0.2221 -> 0.0274` [`-87.66%`]), the 14-domain randomized citation trial (`1,260` slots: `54.29%` Trojan / `57.38%` ungrounded -> `2.86%` gated -> `100.0%` closed-loop verified yield, `-90.41%` median CoT tokens across 210 unique final traces), and 120-disease Mendelian HPO perturbation (`n = 359` canonical 32k calls: `30.92%` baseline `Recall@10` [`111/359`], `2.22%` median first-mention CoT depth, `27.02%` genuine length-ceiling truncation rescued by `CoT-SRAD` `+10` net diagnoses to `33.70%`). `DeepSeek-V4-Pro` served strictly as the paired open-CoT white-box replication on the 120-disease Mendelian HPO benchmark (`n = 271` canonical 32k calls: `30.26%` baseline `Recall@10` [`82/271`], `del_topIC` with pooled intact $d = 0\%$ `34.7% -> 29.0% -> 28.6%` [$p = 0.525$; strict single-arm `37.0% -> 29.0% -> 28.6%`], whereas `del_lowIC_matched` drops to `15.4%` at 50% deletion [$p = 0.0362$, Table S4], `1.95%` median first-mention depth, `26.94%` genuine length-ceiling truncation rescued by `CoT-SRAD` `+12` net diagnoses to `34.69%` [`+22` pooled with `GLM-5.3`, `30.63% -> 34.13%`, exact two-sided McNemar $p = 4.77 \\times 10^{-7}$]; verbalized confidence was not elicited in the white-box `Exp C` prompt schema)."
    )
    assert old_s7_b1 in txt, "Missing old Table S7 Part B anchor"
    txt = txt.replace(old_s7_b1, new_s7_b1, 1).replace("across 5 quantile bins", "across 10 equal-width bins")

    # 8. Update Table S8 joint inverse-Hessian SEs + v3.3 claim-scoped Entrez note + Table S9
    txt = txt.replace("+0.461 ± 0.483", "+0.461 ± 0.493").replace(
        "-0.456 ± 0.477", "-0.456 ± 0.493"
    ).replace(
        "+0.179 ± 0.423", "+0.179 ± 0.425"
    ).replace(
        "+0.657 ± 0.468", "+0.657 ± 0.497"
    )

    p_arm = v33["prospective_v33"]["by_arm"]
    p_wilc = v33["prospective_v33"]["dossier_20_paired_wilcoxon_p"]
    s8_note = (
        f"\n\n*Out-of-loop orthogonal DeBERTa-v3 claim-support and live NCBI PublicationType audit (`n = 240` primary prospective slots plus `120` dossier-wide controls, evaluated on title-plus-abstract premises under the unified four-part conjunctive criterion: entity-anchored Tier-2 topical match, shared focal claim-token presence, $P_{{\\text{{contra}}}} < 0.25$, and entailment ratio $P_{{\\text{{entail}}}} / (P_{{\\text{{entail}}}} + P_{{\\text{{contra}}}}) \\ge 0.50$; never accessed during retrieval):* "
        f"Ungated parametric citations achieved `73.33%` (`88/120`) topical match (`73.33%` [`88/120`] primary research articles among verified topical slots) and `{p_arm['ungated']['unified_focal_supported_pct']:.2f}%` (`72/120`) out-of-loop claim support (`56.67%` [`68/120`] at strict entailment ratio $\\ge 0.70$); "
        f"dossier-wide Boolean handoff achieved `100.0%` (`120/120`) topical match (`59.17%` [`71/120`] primary research articles and `40.83%` [`49/120`] reviews) and `{p_arm['closedloop_star_audit']['unified_focal_supported_pct']:.2f}%` (`61/120` under unified focal-token check; `66/120` [`55.00%`] archived) slot-specific claim support; "
        f"upgraded **Claim-Scoped Lexical Entrez Handoff** (`retmax=20` Tier A-D Boolean cascade collecting $\\ge 12$ candidates after completing the active tier + lexical TF ranking with `+1.0` non-review bonus) achieved **`100.0%` (`120/120`) entity-anchored topical match** (**`{p_arm['closedloop_claim_scoped_v32']['primary_nonreview_pct']:.1f}%` [`96/120`] primary non-review research articles and `20.0%` [`24/120`] peer-reviewed reviews**, cutting review reliance by more than half vs. dossier-wide queries) and lifted out-of-loop DeBERTa-v3 claim support to "
        f"**`{p_arm['closedloop_claim_scoped_v32']['unified_focal_supported_pct']:.2f}%` (`105/120`, 20-dossier paired Wilcoxon signed-rank $p = {p_wilc:.5f}$, slot Fisher exact $p = 1.78 \\times 10^{{-6}}$ vs. ungated; "
        f"`81.67%` [`98/120`] at strict $\\ge 0.70$, $p = 4.27 \\times 10^{{-5}}$)** at zero additional LLM calls. Stage-4 post-neutralization `100.0%` (`180/180`) order consistency reflects deterministic algebraic symmetry of bidirectional discordant-pair neutralization (`0.5 : 0.5`)."
    )
    txt = txt.strip() + s8_note + "\n\n" + build_table_s9_md(v32, v33) + "\n"
    txt = txt.replace(" — ", ", ").replace("—", "-")

    os.makedirs(os.path.dirname(OUT_SI_MD), exist_ok=True)
    io.open(OUT_SI_MD, "w", encoding="utf-8").write(txt)
    print("Saved Document S1 markdown ->", OUT_SI_MD)

    # 9. Build Tables_S1_to_S9_Patterns_v3.4.xlsx
    xl_in = pd.ExcelFile(V31_SUPP_XLSX)
    os.makedirs(os.path.dirname(OUT_SUPP_XLSX), exist_ok=True)
    u1 = v32["block1_external_robin_nature2026_audit"]
    st9_wt = u1["supp_table_9_assay_citations"]["crow_paperqa2_15_proposals"]
    st9_ab = u1["supp_table_9_assay_citations"]["o4mini_parametric_15_proposals"]
    st68 = u1["supp_tables_6_to_8_drug_dossier_citations"]
    wt_doi = st68["wildtype_unique_dossier_doi_audit"]
    st7_sh = st68["by_tournament_sheet"]["Supp Table 7"]
    st8_sh = st68["by_tournament_sheet"]["Supp Table 8"]
    rv60 = v33["external_robin_v33"]["verbatim_60_labels"]
    rv59 = v33["external_robin_v33"]["deduplicated_59_trehalose_merged"]
    j_se = v33["prospective_v33"]["stage2_joint_hessian_se"]

    with pd.ExcelWriter(OUT_SUPP_XLSX, engine="openpyxl") as writer:
        for sh in xl_in.sheet_names:
            if sh.startswith("Table_S4"):
                df_s4.to_excel(writer, sheet_name=sh[:31], index=False)
                continue
            df = xl_in.parse(sh)
            if sh == "Table_S8_ClosedLoop_Reruns":
                cs_df = pd.read_csv(os.path.join(EXEC_DIR, "data", "block5_closedloop", "block5_prospective_240slots_claim_scoped_v33.csv"))
                u_by_r = cs_df[cs_df["protocol_mode"] == "ungated"].groupby("run_id")["unified_focal_claim_supported"].mean() * 100.0
                c_by_r = cs_df[cs_df["protocol_mode"] != "ungated"].groupby("run_id")["unified_focal_claim_supported"].mean() * 100.0
                p_by_r = cs_df[cs_df["protocol_mode"] != "ungated"].groupby("run_id")["is_primary_nonreview_article"].mean() * 100.0
                df["Joint_Hessian_Gamma_SE"] = [j_se.get(str(r), {}).get("se_joint_hessian", np.nan) for r in df["Run_ID"]]
                df["Ungated_OutOfLoop_DeBERTa_ClaimSupport_Pct"] = [round(float(u_by_r.get(r, p_arm["ungated"]["unified_focal_supported_pct"])), 2) for r in df["Run_ID"]]
                df["ClaimScoped_OutOfLoop_DeBERTa_ClaimSupport_Pct"] = [round(float(c_by_r.get(r, p_arm["closedloop_claim_scoped_v32"]["unified_focal_supported_pct"])), 2) for r in df["Run_ID"]]
                df["ClaimScoped_Primary_Research_Pct"] = [round(float(p_by_r.get(r, p_arm["closedloop_claim_scoped_v32"]["primary_nonreview_pct"])), 2) for r in df["Run_ID"]]
            df.to_excel(writer, sheet_name=sh[:31], index=False)

        rows_s9 = [
            {"Audit_Dimension": "Wild-Type Crow Assay DOI Slot Existence (80/82 slots; 74/76 distinct DOIs)", "Value": st9_wt["tier1_existent_pct"], "Unit": "%"},
            {"Audit_Dimension": "Wild-Type Crow Assay PaperQA2 Low-Quality/Predatory Warnings (44/86)", "Value": st9_wt["paperqa2_own_predatory_flag_pct_of_96_refs"], "Unit": "%"},
            {"Audit_Dimension": "Ablated o4-mini Nonexistent/Fabricated Assay Citations (59/127)", "Value": st9_ab["reported_hallucinated_pct"], "Unit": "%"},
            {"Audit_Dimension": "Wild-Type Top-10 Dossier Non-Ocular Title/Abstract Citations (35/125 slots; 123 distinct DOIs, 6 shared with Supp Table 9 = 193 unique DOIs)", "Value": wt_doi["cross_tissue_extrapolation_pct"], "Unit": "%"},
            {"Audit_Dimension": "Falcon-Ablated Top-10 Dossier Unverified Citations (50/98)", "Value": st7_sh["ablated_top10_unverified_pct"], "Unit": "%"},
            {"Audit_Dimension": "Crow+Falcon-Ablated Top-10 Dossier Unverified Citations (45/92)", "Value": st8_sh["ablated_top10_unverified_pct"], "Unit": "%"},
            {"Audit_Dimension": "Unadjusted Robin BTL vs Wet-Lab Phagocytosis Spearman Rho", "Value": 0.3214, "Unit": "rho (p=0.4821)"},
            {"Audit_Dimension": "OA-BTL Rescued Effectors in Strict Top Quartile (Ranks 1-15/60)", "Value": 4, "Unit": f"of 5 tested (80.0%, Fisher p={rv60['strict_top_quartile_fisher_p']:.4f})"},
            {"Audit_Dimension": "OA-BTL Rescued Effectors in Top 16 of 60 (Ranks 2-16/60, top 26.7%)", "Value": 5, "Unit": f"of 5 tested (100%, MW p={rv60['mw_5effectors_two_sided_p']:.4f})"},
            {"Audit_Dimension": "OA-BTL Rescued Effectors Mean Normalized Phagocytosis MFI (5 Effectors)", "Value": rv60["mean_5effectors"], "Unit": f"fold vs remaining 55 mean {rv60['mean_non_effectors']:.4f}"},
            {"Audit_Dimension": "Sensitivity: 4 Canonical MERTK/LXR Agonists Excluding MFG-E8 (60 Labels)", "Value": rv60["mean_4agonists"], "Unit": f"fold (p={rv60['mw_4agonists_excl_mfge8_p']:.4f} vs 55 controls; p={rv60['mw_4agonists_vs_all_remaining_p']:.4f} incl. MFG-E8)"},
            {"Audit_Dimension": "Sensitivity: Deduplicated 59 Compounds (Merging trehalose/trehelose)", "Value": rv59["mean_5effectors"], "Unit": f"5-effector MW p={rv59['mw_5effectors_two_sided_p']:.4f}; 4-agonist p={rv59['mw_4agonists_excl_mfge8_p']:.4f} (excl. MFG-E8)"},
        ]
        pd.DataFrame(rows_s9).to_excel(writer, sheet_name="Table_S9_External_Robin_Audit", index=False)

    print("Saved Tables S1-S9 workbook ->", OUT_SUPP_XLSX)


if __name__ == "__main__":
    main()
