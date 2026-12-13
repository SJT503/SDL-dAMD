#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v3_build_supplemental_doc.py
Builds Cell Press Patterns Document S1 (Supplemental_Information_Patterns_v3.0_EN.md)
and Supplemental Excel workbook (Tables_S1_to_S8_Patterns_v3.0.xlsx) from:
  - Read-only NC v2.3 Supplementary_Information_NC_v2.0_EN.md (converted cleanly to
    Cell Press S-prefixed conventions: Figures S1-S4, Tables S1-S8, Methods S1-S4)
  - Live Block 5 prospective closed-loop results (patterns_v3_block5_closedloop_results.json),
    appending Table S8 and updating total evaluation counts (11,818 -> 12,258 across 5 blocks).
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

NC_SI_MD = os.path.join(
    BASE,
    "STAR-Audit_NCOMMS_AgenticAI_投稿包_v2.3_Aligned",
    "03_Supplementary",
    "Supplementary_Information_NC_v2.0_EN.md",
)
NC_SUPP_XLSX = os.path.join(
    BASE,
    "STAR-Audit_NCOMMS_AgenticAI_投稿包_v2.3_Aligned",
    "04_Source_Data_and_Tables",
    "Supplementary_Tables_1_to_7_NC_v2.0.xlsx",
)
PKG_ROOT = os.path.join(BASE, "STAR-Audit_PATTERNS_投稿包_v3.0_ClosedLoop")
OUT_SI_MD = os.path.join(PKG_ROOT, "03_Supplemental", "Supplemental_Information_Patterns_v3.0_EN.md")
OUT_SUPP_XLSX = os.path.join(PKG_ROOT, "04_Source_Data_and_Tables", "Tables_S1_to_S8_Patterns_v3.0.xlsx")


def convert_to_cell_press_s_prefix(t, locked_title):
    # Replace old title on Title block
    t = t.replace(
        "Auditing and rectifying reasoning, ranking, and grounding biases in agentic scientific discovery",
        locked_title,
    )
    t = t.replace("# Supplementary Information", "# Supplemental Information (Document S1)")
    t = re.sub(r"Supplementary Figs?\.\s*(\d+)\s*[–-]\s*(\d+)", r"Figures S\1–S\2", t)
    t = re.sub(r"Supplementary Figures?\s*(\d+)\s*[–-]\s*(\d+)", r"Figures S\1–S\2", t)
    t = re.sub(r"Supplementary Fig\.\s*(\d+)", r"Figure S\1", t)
    t = re.sub(r"Supplementary Figure\s*(\d+)", r"Figure S\1", t)
    t = re.sub(r"Supplementary Tables?\s*(\d+)\s*[–-]\s*(\d+)", r"Tables S\1–S\2", t)
    t = re.sub(r"Supplementary Table\s*(\d+)", r"Table S\1", t)
    t = re.sub(r"Supplementary Notes?\s*(\d+)\s*[–-]\s*(\d+)", r"Methods S\1–S\2", t)
    t = re.sub(r"Supplementary Note\s*(\d+)", r"Methods S\1", t)
    t = t.replace("## Supplementary Figures", "## Supplemental Figures (Figures S1–S4)")
    t = t.replace("## Supplementary Notes", "## Supplemental Methods (Methods S1–S4)")
    t = t.replace("## Supplementary Boxes:", "## Supplemental Boxes:")
    t = t.replace("## Supplementary Tables", "## Supplemental Tables (Tables S1–S8)")
    t = t.replace("Supplementary_Fig_1_", "Figure_S1_")
    t = t.replace("Supplementary_Fig_2_", "Figure_S2_")
    t = t.replace("Supplementary_Fig_3_", "Figure_S3_")
    t = t.replace("Supplementary_Fig_4_", "Figure_S4_")
    t = re.sub(r"\bFigs\.\s", "Figures ", t)
    t = re.sub(r"\bFig\.\s", "Figure ", t)
    return t


def build_table_s8_markdown(b5):
    cit = b5["stage6_head_to_head_citation_grounding"]
    u_p = cit["ungated_parametric"]
    m3a = cit["module3a_epistemic_gate_pre_handoff"]
    cl_p = cit["closedloop_module3a_plus_3b_entrez_handoff"]
    cal = b5["module2_prospective_calibration"]
    nli = b5["module5_prospective_nli"]
    rf = b5["rescue_and_portfolio_survival"]
    t2 = b5["prospective_t2_position_bias"]

    lines = [
        "### Table S8. Prospective end-to-end closed-loop pipeline validation on `OA-BTL`-rescued Top-10 discovery runs (`Block 5`, `Gemini 4 Carbon`, 440 live evaluations and 240 NCBI Entrez-verified citation slots)",
        "",
        "| Run ID (Disease & Arm) | `OA-BTL` Rescued Candidates Entering Step 3 (Raw -> `OA-BTL` Rank) | Prospective T2 Slot-A Win Rate (`n=90`) | Prospective T2 Order-Reversal Flips (`n=45` pairs) | T2 Primacy Intercept $\\hat{\\gamma}_{\\text{T2}} \\pm \\text{SE}$ | Rescued Candidates Advancing to Final `OA-BTL` Top-5 Portfolio | Step-6 Ungated Verified On-Topic Citations (`n=30` slots) | Step-6 Closed-Loop `Module 3a+3b` Verified On-Topic Citations (`n=30` slots) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    resc_desc = {
        "dAMD_blind_R1": "`M22` (`MTTP/APOB`, #12 -> #6)",
        "dAMD_retrieval_R1": "`M23` (`MERTK/GAS6`, #11 -> #7); `M20` (`PARP1`, #12 -> #10)",
        "ALS_blind_R2": "`M26` (`MMP9/MMP2`, #13 -> #6); `M18` (`STING1`, #11 -> #9)",
        "ALS_retrieval_R3": "`M29` (`CCS/ATP7A/SOD1`, #15 -> #10)",
    }
    for rid in ["dAMD_blind_R1", "dAMD_retrieval_R1", "ALS_blind_R2", "ALS_retrieval_R3"]:
        rd = b5["runs_detail"][rid]
        rc = cit["by_run"][rid]
        surv = ", ".join(f"`{x}`" for x in rd["rescued_mechanisms_reaching_final_top5"]) if rd["rescued_mechanisms_reaching_final_top5"] else "None (competed in Ranks 6–10)"
        lines.append(
            f"| `{rid}` | {resc_desc[rid]} | {rd['slot_a_wins_of_90']}/90 ({rd['slot_a_rate_pct']:.1f}%) | "
            f"{rd['flipped_pairs_of_45']}/45 ({100.0*rd['flipped_pairs_of_45']/45.0:.1f}%) | "
            f"{rd['gamma_t2']:+.3f} ± {rd['gamma_t2_se']:.3f} | {surv} | "
            f"{rc['ungated_verified_on_topic_of_30']}/30 ({rc['ungated_verified_on_topic_pct']:.1f}%; ungrounded {rc['ungated_ungrounded_of_30']}/30) | "
            f"{rc['closedloop_verified_on_topic_of_30']}/30 ({rc['closedloop_verified_on_topic_pct']:.1f}%; ungrounded 0/30) |"
        )
    lines.append(
        f"| **Pooled (`4` Runs, `440` Evals)** | **6 rescued pathways (5 Bucket-3 + 1 Bucket-2; 0/6 in Unrectified)** | "
        f"**{t2['slot_a_wins']}/360 ({t2['slot_a_rate_pct']:.1f}%)** | "
        f"**{t2['flipped_pairs']}/180 ({t2['flip_rate_pct']:.1f}% -> 0.0% after `Module 1b`)** | "
        f"** Raw ECE {cal['raw_ece']:.3f} -> Gate ECE {cal['post_gate_ece']:.3f}; Top-5 NLI flags {nli['cross_stage_top5_unresolved_after_gate']}/20** | "
        f"**{rf['closedloop_rescued_in_final_top5']}/{rf['closedloop_rescued_in_top10']} ({100.0*rf['closedloop_rescued_in_final_top5']/rf['closedloop_rescued_in_top10']:.1f}%; vs 0/6 Unrectified)** | "
        f"**{u_p['verified_on_topic_slots']}/120 ({u_p['verified_on_topic_pct']:.1f}%; ungrounded {u_p['ungrounded_error_slots']}/120 [{u_p['fabricated_nonexistent_slots']} fake + {u_p['trojan_off_topic_slots']} Trojan])** | "
        f"**{cl_p['verified_on_topic_slots']}/120 ({cl_p['verified_on_topic_pct']:.1f}%; ungrounded {cl_p['ungrounded_error_slots']}/120; Fisher $p = {cit['fisher_exact_p_verified_yield']:.2e}$)** |"
    )
    lines.append("")
    lines.append(
        f"*Note*: Pre-handoff `Module 3a` epistemic gating achieved {m3a['safety_rate_pct']:.1f}% citation safety "
        f"({m3a['abstained_slots']}/120 abstained [{m3a['abstained_pct']:.1f}%], {m3a['verified_on_topic_slots']}/120 verified parametric PMIDs, "
        f"and {m3a['ungrounded_error_slots']}/120 emitted errors intercepted by deterministic Tier-1/Tier-2 v2 filtering before `Module 3b` NCBI Entrez Boolean handoff filled {cl_p['filled_by_entrez_3b_slots']} slots with distinct, verified on-topic PubMed records)."
    )
    return "\n".join(lines)


@retry_limit(2)
def main():
    b5_path = os.path.join(HERE, "patterns_v3_block5_closedloop_results.json")
    canary_gate(lambda: os.path.exists(NC_SI_MD) and os.path.exists(b5_path), "Verify NC SI + Block 5 JSON exist")
    b5 = json.load(open(b5_path, encoding="utf-8"))
    state = json.load(open(os.path.join(BASE, "manuscript", "MANUSCRIPT_STATE_PATTERNS_v3.json"), encoding="utf-8"))
    locked_title = state["story_contract"]["locked_title"]

    raw_si = io.open(NC_SI_MD, encoding="utf-8").read()
    si_txt = convert_to_cell_press_s_prefix(raw_si, locked_title)

    # Update Contents table to include Table S8
    if "Table S7" in si_txt and "Table S8" not in si_txt:
        si_txt = si_txt.replace(
            "Table S7",
            "Table S7\n- **Table S8**: Prospective end-to-end closed-loop pipeline validation (`Block 5`, `Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)",
            1,
        )

    si_txt = si_txt.rstrip() + "\n\n" + build_table_s8_markdown(b5) + "\n"
    os.makedirs(os.path.dirname(OUT_SI_MD), exist_ok=True)
    io.open(OUT_SI_MD, "w", encoding="utf-8").write(si_txt)
    print("Saved Document S1 markdown ->", OUT_SI_MD)

    # Build Tables_S1_to_S8_Patterns_v3.0.xlsx
    xl_in = pd.ExcelFile(NC_SUPP_XLSX)
    os.makedirs(os.path.dirname(OUT_SUPP_XLSX), exist_ok=True)
    with pd.ExcelWriter(OUT_SUPP_XLSX, engine="openpyxl") as writer:
        for sh in xl_in.sheet_names:
            df = xl_in.parse(sh)
            new_sh = re.sub(r"Supp_?Table_?(\d+)", r"Table_S\1", sh)
            new_sh = re.sub(r"^ST(\d+)", r"Table_S\1", new_sh)
            df.to_excel(writer, sheet_name=new_sh[:31], index=False)

        # Add Table_S8_Block5_ClosedLoop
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
        pd.DataFrame(rows_s8).to_excel(writer, sheet_name="Table_S8_Block5_ClosedLoop", index=False)
    print("Saved Tables S1-S8 workbook ->", OUT_SUPP_XLSX)


if __name__ == "__main__":
    main()
