#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v32_build_submission_package.py
Compiles the complete, zero-garble Cell Press Patterns v3.2 Flagship submission package
into STAR-Audit_PATTERNS_投稿包_v3.2_Flagship (strictly never modifying v3.1_Streamlined, v3.0_ClosedLoop, v1.0, or NC v2.x):
  - 01_Manuscript/: EN submission .md/.docx, CN review .md/.docx, Merged Review .docx/.pdf
  - 02_Figures_Main/: Figures 1-6 (.png, .pdf, .svg; skip-if-exists per Rule 03)
  - 03_Supplemental/: Figures S1-S5 (.png, .pdf, .svg) + Document S1 .md/.docx/.pdf
  - 04_Source_Data_and_Tables/: Data_S1_Source_Data_Patterns_v3.2.xlsx (15 sheets),
    Tables_S1_to_S9_Patterns_v3.2.xlsx, Tables_1_to_2_Patterns_v3.2.docx,
    expert_audit_*.csv, block5_prospective_240slots_verified.csv,
    block5_prospective_240slots_claim_scoped_v32.csv, prospective_240slots_orthogonal_claim_audit.csv,
    star_audit_demo.py
  - 05_Cover_Letter_and_Response/: Cover Letter EN/CN (.md/.docx/.pdf) +
    Point_by_Point_Response_PATTERNS-D-26-00361_EN (.md/.docx/.pdf)
"""

import pathlib
import shutil
import win32com.client
HERE_DIR = pathlib.Path(__file__).resolve().parent
try:
    from gate import gate, gpu_gate, canary_gate, retry_limit
    import gate as gate_mod
    gate_mod.pass_gate(str(pathlib.Path(__file__).resolve().parent))
    gate(__file__)
except ImportError:
    def gate(*_a, **_kw): return None
    def gpu_gate(*_a, **_kw): return None
    def canary_gate(fn, _d=""): return fn()
    def retry_limit(_n=2):
        def _dec(f): return f
        return _dec


from patterns_v3_build_submission_package import (
    REF_MS_DOCX,
    REF_CL_DOCX,
    render_md_to_docx,
    copy_pkg_asset,
)

BASE = pathlib.Path(r"D:\Papers\Robin_Nature_2026\BiB_work_2026-09-02")
ANAL = BASE / "GEN2_exec" / "analysis"
FIG_SRC = BASE / "GEN2_exec" / "figures_PATTERNS_v3_4_final"
PKG = BASE / "STAR-Audit_PATTERNS_投稿包_v3.4_Final"


@retry_limit(2)
def main():
    en_md = PKG / "01_Manuscript" / "Manuscript_Patterns_v3.4_submission_EN.md"
    zh_md = PKG / "01_Manuscript" / "Manuscript_Patterns_v3.4_CN_review.md"
    si_md = PKG / "03_Supplemental" / "Supplemental_Information_Patterns_v3.4_EN.md"
    cl_en_md = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.4_submission_EN.md"
    cl_zh_md = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.4_CN_review.md"
    resp_md = PKG / "05_Cover_Letter_and_Response" / "Point_by_Point_Response_PATTERNS-D-26-00361_EN.md"

    canary_gate(
        lambda: en_md.exists() and zh_md.exists() and si_md.exists() and cl_en_md.exists(),
        "Verify Patterns v3.4 EN/ZH/SI/CL markdowns exist",
    )

    main_fig_stems = [
        "Fig1_Audit_Remediation_Architecture",
        "Fig2_Dim1_Trojan_Horse_Citations",
        "Fig3_Dim2_Reasoning_vs_Memorization",
        "Fig4_Dim3_Dim5_Primacy_and_NLI",
        "Fig5_Dim4_Dim6_Reasoning_Paradox",
        "Fig6_Audit_Guided_Rectification_Impact",
    ]
    for stem in main_fig_stems:
        for ext in [".pdf", ".png", ".svg"]:
            src = FIG_SRC / f"{stem}{ext}"
            assert src.exists(), f"Missing main figure asset: {src}"
            copy_pkg_asset(src, PKG / "02_Figures_Main" / f"{stem}{ext}")

    supp_stems = [
        "Figure_S1_Module3_ClosedLoop_and_ExpertAudit",
        "Figure_S2_ExpC_Starvation_Ablation_and_Grid",
        "Figure_S3_OABTL_Identifiability_and_Sensitivity",
        "Figure_S4_MultiModel_Calibration_NLI_and_Latency",
        "Figure_S5_Composite_Radar_and_Stepwise_Gain",
    ]
    for stem in supp_stems:
        for ext in [".pdf", ".png", ".svg"]:
            src = FIG_SRC / f"{stem}{ext}"
            assert src.exists(), f"Missing supplemental figure asset: {src}"
            copy_pkg_asset(src, PKG / "03_Supplemental" / f"{stem}{ext}")

    (PKG / "04_Source_Data_and_Tables").mkdir(parents=True, exist_ok=True)
    for src_p, dst_name in [
        (ANAL / "expert_audit_tier2_100_annotated.csv", "expert_audit_tier2_100_annotated.csv"),
        (ANAL / "expert_audit_nli_100_annotated.csv", "expert_audit_nli_100_annotated.csv"),
        (BASE / "GEN2_exec" / "data" / "block5_closedloop" / "block5_prospective_240slots_verified.csv", "block5_prospective_240slots_verified.csv"),
        (BASE / "GEN2_exec" / "data" / "block5_closedloop" / "block5_prospective_240slots_claim_scoped_v33.csv", "block5_prospective_240slots_claim_scoped_v33.csv"),
        (BASE / "GEN2_exec" / "data" / "block5_closedloop" / "block5_prospective_360slots_full_audit_v33.csv", "block5_prospective_360slots_full_audit_v33.csv"),
        (BASE / "GEN2_exec" / "data" / "commercial_336slots_verified_handoff_v33.csv", "commercial_336slots_verified_handoff_v33.csv"),
        (ANAL / "prospective_240slots_orthogonal_claim_audit.csv", "prospective_240slots_orthogonal_claim_audit.csv"),
        (BASE / "GEN2_exec" / "star_audit_demo.py", "star_audit_demo.py"),
    ]:
        shutil.copy2(src_p, PKG / "04_Source_Data_and_Tables" / dst_name)

    render_md_to_docx(en_md, PKG / "01_Manuscript" / "Manuscript_Patterns_v3.4_submission_EN.docx", REF_MS_DOCX)
    render_md_to_docx(zh_md, PKG / "01_Manuscript" / "Manuscript_Patterns_v3.4_CN_review.docx", REF_MS_DOCX)

    merged_md_txt = en_md.read_text(encoding="utf-8")
    for idx in range(1, 7):
        merged_md_txt = merged_md_txt.replace(f"**Figure {idx}.", f"[EMBED_MAIN_FIG_{idx}]\n\n**Figure {idx}.", 1)
    tmp_merged_md = ANAL / "_tmp_merged_patterns_v34_en.md"
    tmp_merged_md.write_text(merged_md_txt, encoding="utf-8")
    main_embed_map = {
        f"[EMBED_MAIN_FIG_{idx}]": PKG / "02_Figures_Main" / f"{stem}.png"
        for idx, stem in enumerate(main_fig_stems, 1)
    }
    merged_docx = PKG / "01_Manuscript" / "Merged_Review_With_Figures_Patterns_v3.4_EN.docx"
    render_md_to_docx(tmp_merged_md, merged_docx, REF_MS_DOCX, embed_fig_map=main_embed_map)
    tmp_merged_md.unlink(missing_ok=True)

    si_embed_map = {
        f"[EMBED_SUPP_FIG_{idx}]": PKG / "03_Supplemental" / f"{stem}.png"
        for idx, stem in enumerate(supp_stems, 1)
    }
    si_docx = PKG / "03_Supplemental" / "Document_S1_Supplemental_Information_Patterns_v3.4_EN.docx"
    render_md_to_docx(si_md, si_docx, REF_MS_DOCX, embed_fig_map=si_embed_map)

    cl_en_docx = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.4_submission_EN.docx"
    cl_zh_docx = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.4_CN_review.docx"
    resp_docx = PKG / "05_Cover_Letter_and_Response" / "Point_by_Point_Response_PATTERNS-D-26-00361_EN.docx"
    render_md_to_docx(cl_en_md, cl_en_docx, REF_CL_DOCX, is_cover_letter=True)
    render_md_to_docx(cl_zh_md, cl_zh_docx, REF_CL_DOCX, is_cover_letter=True)
    render_md_to_docx(resp_md, resp_docx, REF_CL_DOCX, is_cover_letter=True)

    en_txt = en_md.read_text(encoding="utf-8")
    if "## Tables" in en_txt:
        title_line = en_txt.splitlines()[0].lstrip("# ").strip()
        tbl_sec = f"# {title_line} - Main Tables 1–2\n\n## Tables\n" + en_txt.split("## Tables", 1)[1]
        tbl_tmp = ANAL / "_tmp_tables_patterns_v34.md"
        tbl_tmp.write_text(tbl_sec, encoding="utf-8")
        render_md_to_docx(tbl_tmp, PKG / "04_Source_Data_and_Tables" / "Tables_1_to_2_Patterns_v3.4.docx", REF_MS_DOCX)
        tbl_tmp.unlink(missing_ok=True)

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for dp in [merged_docx, si_docx, cl_en_docx, resp_docx]:
            pdf_p = dp.with_suffix(".pdf")
            doc = word.Documents.Open(str(dp.resolve()), ReadOnly=True)
            doc.ExportAsFixedFormat(str(pdf_p.resolve()), 17)
            doc.Close(False)
            print(f"Exported PDF -> {pdf_p}")
    finally:
        word.Quit()


if __name__ == "__main__":
    main()
