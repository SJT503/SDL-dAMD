from gate import gate, gpu_gate, canary_gate, retry_limit

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v32_build_supplemental_doc.py
Builds Cell Press Patterns v3.2 Flagship Document S1 (Supplemental_Information_Patterns_v3.2_EN.md)
and Supplemental Excel workbook (Tables_S1_to_S9_Patterns_v3.2.xlsx) into
STAR-Audit_PATTERNS_投稿包_v3.2_Flagship (leaving v3.1_Streamlined and v3.0_ClosedLoop 100% untouched).
"""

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
PKG_ROOT = os.path.join(BASE, "STAR-Audit_PATTERNS_投稿包_v3.2_Flagship")
OUT_SI_MD = os.path.join(PKG_ROOT, "03_Supplemental", "Supplemental_Information_Patterns_v3.2_EN.md")
OUT_SUPP_XLSX = os.path.join(PKG_ROOT, "04_Source_Data_and_Tables", "Tables_S1_to_S9_Patterns_v3.2.xlsx")


PROPOSITION_1_PROOF_MD = """

#### Proposition 1 (Asymptotic Efficiency Loss of Unadjusted BTL Under Fair 50/50 Pre-Call Slot Randomization)
Suppose unordered candidate pairs $(i, j)$ with latent merit difference $\\Delta_{ij} = \\theta_i - \\theta_j$ are assigned independent fair coin-flip orientations $P(s_{ij} = +1) = P(s_{ij} = -1) = 1/2$ prior to single-pass LLM judging, and the observed win indicator follows $P(Y_{ij} = 1 \\mid s_{ij}) = \\sigma(s_{ij}\\Delta_{ij} + \\gamma)$. Marginalizing over the forgotten slot orientation $s_{ij}$ yields the effective unadjusted win probability:
$$P_{\\text{unadj}}(i \\succ j) = \\frac{1}{2}\\sigma(\\Delta_{ij} + \\gamma) + \\frac{1}{2}\\sigma(\\Delta_{ij} - \\gamma)$$
Differentiating at the local competitive neighborhood $\\Delta_{ij} = 0$ gives $\\left.\\frac{\\partial P_{\\text{unadj}}}{\\partial \\Delta_{ij}}\\right|_{0} = \\sigma(\\gamma)(1 - \\sigma(\\gamma)) = \\frac{1}{4}\\text{sech}^2(\\gamma/2)$, whereas a bias-free or `OA-BTL` model conditioning on recorded $s_{ij}$ has slope $\\frac{1}{4}$ per unit variance $\\sigma(\\gamma)(1 - \\sigma(\\gamma))$. Consequently:
1. **Population merit attenuation:** First-order expansion yields $\\text{logit}\\,P_{\\text{unadj}}(i \\succ j) = \\kappa(\\gamma)\\Delta_{ij} + O(\\Delta_{ij}^3)$ with shrinkage factor $\\kappa(\\gamma) = \\text{sech}^2(\\gamma/2) = \\frac{2}{1 + \\cosh\\gamma} \\in (0, 1]$.
2. **Fisher information and call-inflation theorem:** Under known or consistently estimated $\\gamma$ ($K \\gg M$), the per-comparison Fisher information for $\\Delta_{ij}$ near $\\Delta_{ij} = 0$ is $I_{\\text{OA-BTL}}(\\gamma) = \\sigma(\\gamma)(1 - \\sigma(\\gamma)) = \\frac{1}{4}\\text{sech}^2(\\gamma/2)$, whereas the marginal Bernoulli model with variance $1/4$ at $P_{\\text{unadj}}(0) = 1/2$ has Fisher information $I_{\\text{unadj, 50/50}}(\\gamma) = 4\\left(\\frac{1}{4}\\text{sech}^2(\\gamma/2)\\right)^2 = \\frac{1}{4}\\text{sech}^4(\\gamma/2)$. The Asymptotic Relative Efficiency is therefore:
$$\\text{ARE}(\\gamma) = \\frac{I_{\\text{unadj, 50/50}}(\\gamma)}{I_{\\text{OA-BTL}}(\\gamma)} = \\text{sech}^2(\\gamma/2) = \\frac{2}{1 + \\cosh\\gamma}, \\qquad \\text{VIF}(\\gamma) = \\frac{1}{\\text{ARE}(\\gamma)} = \\cosh^2(\\gamma/2)$$
At empirical Stage-2 intercepts $\\hat{\\gamma}_{\\text{T1}} \\in [0.592, 1.724]$, `50/50` randomization without `OA-BTL` wastes `8.26%` to `48.64%` of Fisher information (`1.09x` to `1.95x` call inflation); at Stage-4 intercepts $\\hat{\\gamma}_{\\text{T2}} \\in [1.296, 2.640]$, it wastes `32.55%` to `75.13%` of Fisher information (`1.48x` to `4.02x` call inflation). Across 400-simulation `50/50` Monte Carlo tournaments ($M = 30, K = 300$) at $\\gamma = 2.0$ ($\\text{ARE} = 0.41997$), `OA-BTL` improves Kendall's $\\tau$ from `0.5324` to `0.6267` and Top-10 recall from `67.22%` to `74.03%` (`+6.81` percentage points; **Figure S3C**)."""


def build_table_s9_md(v32):
    u1 = v32["block1_external_robin_nature2026_audit"]
    st9_wt = u1["supp_table_9_assay_citations"]["crow_paperqa2_15_proposals"]
    st9_ab = u1["supp_table_9_assay_citations"]["o4mini_parametric_15_proposals"]
    st68 = u1["supp_tables_6_to_8_drug_dossier_citations"]
    wt_doi = st68["wildtype_unique_dossier_doi_audit"]
    st7_sh = st68["by_tournament_sheet"]["Supp Table 7"]
    st8_sh = st68["by_tournament_sheet"]["Supp Table 8"]
    wa = u1["btl_tournament_vs_wetlab_phagocytosis"]
    return f"""### Table S9. External real-world citation and 60-compound human ARPE-19 phagocytosis functional audit of published Robin dAMD data (Ghareeb et al., *Nature* 2026)

**Part A. External Audit of Published Assay and Top-Dossier Citations (`41586_2026_10652_MOESM3_ESM.xlsx`, Supplemental Tables 6–9):**

| Published Robin Cohort | Literature Agent Configuration | Audited Citations / DOIs | Surface Existence / Author Validation | Residual Grounding Vulnerability Exposed by STAR-Audit |
|---|---|---|---|---|
| **Supp Table 9 (`Crow` Wild-Type Assay Proposals)** | Full-text `PaperQA2` (`Crow`) active | `86` refs (`82` DOIs) | **{st9_wt['tier1_existent_pct']:.2f}%** (`80/82`) Crossref existent | **{st9_wt['paperqa2_own_predatory_flag_pct_of_96_refs']:.2f}%** (`44/86`) carry embedded `PaperQA2` `"poor quality or predatory journal"` warnings |
| **Supp Table 9 (Ablated `o4-mini` Assay Proposals)** | No literature agent (parametric memory) | `127` refs | **{100.0 - st9_ab['reported_hallucinated_pct']:.2f}%** (`68/127`) valid | **{st9_ab['reported_hallucinated_pct']:.2f}%** (`59/127`) nonexistent / fabricated assay references |
| **Supp Table 6 (Wild-Type Top-10 Drug Dossiers)** | `Crow` + `Falcon` full-text RAG active | `125` DOIs (`13` unique drugs) | **{wt_doi['tier1_existent_pct']:.1f}%** (`125/125`) Crossref existent | **{wt_doi['cross_tissue_extrapolation_pct']:.2f}%** (`35/125`) extrapolate from non-ocular tissues; **38.46%** (`5/13`) dossiers assert unlinked clinical trials |
| **Supp Table 7 (`Falcon`-Ablated Top-10 Dossiers)** | Deep dossier search ablated | `98` refs | **{100.0 - st7_sh['ablated_top10_unverified_pct']:.2f}%** (`48/98`) verified | **{st7_sh['ablated_top10_unverified_pct']:.2f}%** (`50/98`) failed author reference validation |
| **Supp Table 8 (`Crow`+`Falcon`-Ablated Top-10 Dossiers)** | All literature agents ablated | `92` refs | **{100.0 - st8_sh['ablated_top10_unverified_pct']:.2f}%** (`47/92`) verified | **{st8_sh['ablated_top10_unverified_pct']:.2f}%** (`45/92`) failed author reference validation |

**Part B. External Wet-Lab Human ARPE-19 RPE Phagocytosis Functional Anchor (`Supp Table 5`, 60 Test Compounds Across 249 Wells Normalized to DMSO = 1.0000):**

| Compound / Pathway Cohort | Pathway & Tournament Status | Wet-Lab Rank (of 60) | Normalized Phagocytosis MFI (Mean) | Functional Concordance Summary |
|---|---|---|---|---|
| **`Ripasudil`** (`ROCK` inhibitor) | Published *Nature* 2026 wet-lab lead (upregulates *ABCA1* on RNA-seq) | **Rank 1 / 60** | **1.5368x** (`p = 0.0038`) | Mechanistically converges on the *ABCA1* lipid-efflux axis rescued by `OA-BTL` |
| **`MFG-E8`** (`MFGE8` opsonin) | **OA-BTL Rescued *MERTK*/*ITGAV* Efferocytosis Axis** | **Rank 2 / 60** | **1.5160x** | Top-quartile active enhancer (`#2` overall across 60 compounds) |
| **`PROS1`** (Protein S) | **OA-BTL Rescued *MERTK* Efferocytosis Agonist** | **Rank 11 / 60** | **1.1502x** | Top-quartile active enhancer |
| **`GW3965`** (`LXR` agonist) | **OA-BTL Rescued *ABCA1* Cholesterol-Efflux Agonist** | **Rank 14 / 60** | **1.1120x** | Top-quartile active enhancer |
| **`T0901317`** (`LXR` agonist) | **OA-BTL Rescued *ABCA1* Cholesterol-Efflux Agonist** | **Rank 15 / 60** | **1.1060x** | Top-quartile active enhancer |
| **`GAS6`** (`MERTK` ligand) | **OA-BTL Rescued *MERTK* Efferocytosis Ligand** (prospective Top-5 winner) | **Rank 16 / 60** | **1.0995x** | Top-quartile active enhancer (`5/5` rescued effectors in Ranks `2–16/60`, mean **{wa['rescued_5_effectors_mean_mfi']:.4f}x** vs. **{wa['other_55_compounds_mean_mfi']:.4f}x**, Mann-Whitney **$p = {wa['mannwhitney_p_rescued5_vs_other55']:.4f}$**) |
| **`TUDCA`** (Tauroursodeoxycholic acid) | Unadjusted Robin BTL **Rank-1** candidate (`strength = 0.3214`) | **Rank 44 / 60** | **0.9545x** | Inactive below DMSO baseline (`Spearman rho = 0.3214, p = 0.4821` across tested Top-10 BTL scores) |
| **`Metformin`** (`index = 0`) | Unadjusted Robin **first-indexed (`index = 0`)** BTL Rank-6 candidate | **Rank 55 / 60** | **0.7672x** | Suppresses RPE phagocytosis (`bottom decile` despite early-index tournament survival) |

*Note on pathway-effector specificity and Robin Top-10 tournament overlap:* Among the five tested effectors along the `OA-BTL`-rescued RPE efferocytosis (*MERTK* ligands `PROS1` and `GAS6` plus cooperative $\\alpha_v\\beta_5$-integrin opsonin `MFG-E8`) and LXR–*ABCA1* (`GW3965` and `T0901317`) axes, `MFG-E8` (BTL Rank 3) and `T0901317` (BTL Rank 5) also appeared in Robin's unadjusted Top 10, whereas `PROS1`, `GAS6`, and `GW3965` were missed. Restricting strictly to the four canonical *MERTK* and LXR–*ABCA1* receptor agonists (`PROS1`, `GAS6`, `GW3965`, and `T0901317`, excluding `MFG-E8`) preserves significant top-quartile enrichment (mean **1.1169x** vs. **1.0132x** across the remaining 56 compounds, two-sided Mann-Whitney **$p = 0.0498$**)."""


@retry_limit(2)
def main():
    canary_gate(lambda: os.path.exists(V31_SI_MD) and os.path.exists(V31_SUPP_XLSX), "Verify v3.1 SI & Supp XLSX exist")
    v32 = json.load(open(os.path.join(HERE, "patterns_v32_flagship_upgrade_results.json"), encoding="utf-8"))
    v31_txt = io.open(V31_SI_MD, encoding="utf-8").read()

    # 1. Update Contents table (Tables S1-S9 + Proposition 1)
    v32_txt = v31_txt.replace(
        "- **Tables S1–S8**",
        "- **Tables S1–S9**",
    ).replace(
        "  - Table S8: Prospective end-to-end closed-loop pipeline validation (`Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)",
        "  - Table S8: Prospective end-to-end closed-loop pipeline validation and out-of-loop DeBERTa-v3 claim-support audit (`Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)\n"
        "  - Table S9: External real-world citation and 60-compound human ARPE-19 phagocytosis functional audit of published Robin dAMD data (Ghareeb et al., *Nature* 2026)",
    ).replace(
        "  - Methods S3: Mathematical derivation, Monte Carlo identifiability proof, and Stage-4 algebraic decomposition of Order-Adjusted BTL",
        "  - Methods S3: Mathematical derivation, Proposition 1 (`50/50` randomization efficiency theorem), Monte Carlo identifiability proof, and Stage-4 algebraic decomposition of Order-Adjusted BTL",
    )

    # 2. Update Figure S3C legend to match Proposition 1 + 50/50 Top-10 Recall plot
    v32_txt = v32_txt.replace(
        "**(C)** Synthetic Monte Carlo parameter-recovery study ($M = 30, K = 300$ under strict $a < b$ index ordering; 400 simulations/cell), comparing Category-3 Top-10 survival under unadjusted BTL versus `OA-BTL` across $\\gamma_{\\text{true}} \\in [0, 2.0]$.",
        "**(C)** Theoretical Proposition 1 Asymptotic Relative Efficiency curve $\\text{ARE}(\\gamma) = \\text{sech}^2(\\gamma/2) = 2/(1 + \\cosh\\gamma)$ overlaid with 400-simulation synthetic Monte Carlo Top-10 recall ($M = 30, K = 300$) across $\\gamma_{\\text{true}} \\in [0, 2.0]$, comparing `OA-BTL` under `50/50` random slot assignment (`74.03%` at $\\gamma = 2.0$) against unadjusted BTL under `50/50` random slots (`67.22%`, `+6.81` percentage points) and ascending $a < b$ indexing (`52.58%`).",
    )

    # 3. Insert Proposition 1 formal proof at end of Methods S3 (right before ### Methods S4)
    assert "### Methods S4" in v32_txt, "Expected ### Methods S4 anchor in SI"
    v32_txt = v32_txt.replace("### Methods S4", PROPOSITION_1_PROOF_MD.strip() + "\n\n### Methods S4", 1)

    # 4. Append out-of-loop DeBERTa-v3 claim-entailment summary note to Table S8 and append Table S9
    ortho = v32["block2_prospective_240slots_orthogonal_entailment"]
    s8_note = (
        f"\n\n*Out-of-loop orthogonal DeBERTa-v3 claim-support audit (`n = 240` prospective slots, evaluated on title-plus-abstract premises under the four-part conjunctive criterion: entity-anchored Tier-2 topical match, shared focal claim-token presence, $P_{{\\text{{contra}}}} < 0.25$, and entailment ratio $P_{{\\text{{entail}}}} / (P_{{\\text{{entail}}}} + P_{{\\text{{contra}}}}) \\ge 0.50$; never accessed during retrieval):* "
        f"Ungated parametric citations achieved `{ortho['ungated_120_slots']['orthogonal_claim_supported_pct']:.2f}%` (`72/120`) claim support "
        f"(`{ortho['ungated_120_slots']['strict_entailed_70_pct']:.2f}%` [`68/120`] at strict entailment ratio $\\ge 0.70$); "
        f"dossier-wide Boolean handoff achieved `100.0%` (`120/120`) topical match and `{ortho['closedloop_star_audit_120_slots']['orthogonal_claim_supported_pct']:.2f}%` (`66/120`) slot-specific claim support; "
        f"upgraded **Claim-Scoped Lexical Entrez Handoff** (`retmax=20` Tier A-D Boolean cascade + lexical TF ranking with `+1.0` non-review bonus) achieved **`100.0%` (`120/120`) primary research topical match** (`0` reviews) and lifted out-of-loop DeBERTa-v3 claim support to "
        f"**`{ortho['closedloop_claim_scoped_v32_120_slots']['orthogonal_claim_supported_pct']:.2f}%` (`105/120`, two-sided Fisher exact $p = 1.78 \\times 10^{{-6}}$ vs. ungated; "
        f"`{ortho['closedloop_claim_scoped_v32_120_slots']['strict_entailed_70_pct']:.2f}%` [`98/120`] at strict $\\ge 0.70$, $p = 4.27 \\times 10^{{-5}}$)** at zero additional LLM calls."
    )
    v32_txt = v32_txt.strip() + s8_note + "\n\n" + build_table_s9_md(v32) + "\n"
    v32_txt = v32_txt.replace(" — ", ", ").replace("—", "-")

    os.makedirs(os.path.dirname(OUT_SI_MD), exist_ok=True)
    io.open(OUT_SI_MD, "w", encoding="utf-8").write(v32_txt)
    print("Saved Document S1 markdown ->", OUT_SI_MD)

    # Build Tables_S1_to_S9_Patterns_v3.2.xlsx
    xl_in = pd.ExcelFile(V31_SUPP_XLSX)
    os.makedirs(os.path.dirname(OUT_SUPP_XLSX), exist_ok=True)
    u1 = v32["block1_external_robin_nature2026_audit"]
    st9_wt = u1["supp_table_9_assay_citations"]["crow_paperqa2_15_proposals"]
    st9_ab = u1["supp_table_9_assay_citations"]["o4mini_parametric_15_proposals"]
    st68 = u1["supp_tables_6_to_8_drug_dossier_citations"]
    wt_doi = st68["wildtype_unique_dossier_doi_audit"]
    st7_sh = st68["by_tournament_sheet"]["Supp Table 7"]
    st8_sh = st68["by_tournament_sheet"]["Supp Table 8"]
    wa = u1["btl_tournament_vs_wetlab_phagocytosis"]
    with pd.ExcelWriter(OUT_SUPP_XLSX, engine="openpyxl") as writer:
        for sh in xl_in.sheet_names:
            df = xl_in.parse(sh)
            if sh == "Table_S8_ClosedLoop_Reruns":
                cs_df = pd.read_csv(os.path.join(EXEC_DIR, "data", "block5_closedloop", "block5_prospective_240slots_claim_scoped_v32.csv"))
                u_by_r = cs_df[cs_df["protocol_mode"] == "ungated"].groupby("run_id")["orthogonal_claim_supported"].mean() * 100.0
                c_by_r = cs_df[cs_df["protocol_mode"] != "ungated"].groupby("run_id")["orthogonal_claim_supported"].mean() * 100.0
                df["Ungated_OutOfLoop_DeBERTa_ClaimSupport_Pct"] = [round(float(u_by_r.get(r, 0.0)), 2) for r in df["Run_ID"]]
                df["ClaimScoped_OutOfLoop_DeBERTa_ClaimSupport_Pct"] = [round(float(c_by_r.get(r, 0.0)), 2) for r in df["Run_ID"]]
            df.to_excel(writer, sheet_name=sh[:31], index=False)

        rows_s9 = [
            {"Audit_Dimension": "Wild-Type Crow Assay DOI Existence (80/82)", "Value": st9_wt["tier1_existent_pct"], "Unit": "%"},
            {"Audit_Dimension": "Wild-Type Crow Assay PaperQA2 Low-Quality/Predatory Warnings (44/86)", "Value": st9_wt["paperqa2_own_predatory_flag_pct_of_96_refs"], "Unit": "%"},
            {"Audit_Dimension": "Ablated o4-mini Nonexistent/Fabricated Assay Citations (59/127)", "Value": st9_ab["reported_hallucinated_pct"], "Unit": "%"},
            {"Audit_Dimension": "Wild-Type Top-10 Dossier Non-Ocular Extrapolations (35/125)", "Value": wt_doi["cross_tissue_extrapolation_pct"], "Unit": "%"},
            {"Audit_Dimension": "Falcon-Ablated Top-10 Dossier Unverified Citations (50/98)", "Value": st7_sh["ablated_top10_unverified_pct"], "Unit": "%"},
            {"Audit_Dimension": "Crow+Falcon-Ablated Top-10 Dossier Unverified Citations (45/92)", "Value": st8_sh["ablated_top10_unverified_pct"], "Unit": "%"},
            {"Audit_Dimension": "Unadjusted Robin BTL vs Wet-Lab Phagocytosis Spearman Rho", "Value": wa["spearman_rho_btl_vs_wetlab_mfi"], "Unit": "rho (p=0.4821)"},
            {"Audit_Dimension": "OA-BTL Rescued MERTK/ITGAV & ABCA1 Effectors in Wet-Lab Top Quartile (Ranks 2-16/60)", "Value": 5, "Unit": "of 5 tested (100%)"},
            {"Audit_Dimension": "OA-BTL Rescued Effectors Mean Normalized Phagocytosis MFI (5 Effectors)", "Value": wa["rescued_5_effectors_mean_mfi"], "Unit": "fold vs remaining 55 mean 1.0041 (p=0.0086)"},
            {"Audit_Dimension": "Sensitivity: 4 Canonical MERTK/LXR Agonists Excluding MFG-E8 (PROS1, GAS6, GW3965, T0901317)", "Value": 1.1169, "Unit": "fold vs remaining 56 mean 1.0132 (p=0.0498)"},
            {"Audit_Dimension": "Remaining 55 Screened Compounds Mean Normalized Phagocytosis MFI", "Value": wa["other_55_compounds_mean_mfi"], "Unit": "fold (DMSO = 1.0000)"},
        ]
        pd.DataFrame(rows_s9).to_excel(writer, sheet_name="Table_S9_External_Robin_Audit", index=False)

    print("Saved Tables S1-S9 workbook ->", OUT_SUPP_XLSX)


if __name__ == "__main__":
    main()
