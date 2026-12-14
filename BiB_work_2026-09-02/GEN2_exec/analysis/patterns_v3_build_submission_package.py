#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v3_build_submission_package.py
Compiles the complete, zero-garble Cell Press Patterns v3.0 Closed-Loop submission package
into STAR-Audit_PATTERNS_投稿包_v3.0_ClosedLoop (never touching v1.0 or NC v2.0..v2.3_Aligned):
  - 01_Manuscript/: EN submission .md/.docx, CN review .md/.docx, Merged Review .docx/.pdf
  - 02_Figures_Main/: Figures 1-6 (.png, .pdf, .svg; skip-if-exists per Rule 03)
  - 03_Supplemental/: Figures S1-S4 (.png, .pdf, .svg) + Document S1 .md/.docx/.pdf
  - 04_Source_Data_and_Tables/: Data_S1_Source_Data_Patterns_v3.0.xlsx (12 sheets),
    Tables_S1_to_S8_Patterns_v3.0.xlsx, Tables_1_to_2_Patterns_v3.0.docx,
    expert_audit_*.csv, block5_prospective_240slots_verified.csv, star_audit_demo.py
  - 05_Cover_Letter_and_Response/: Cover Letter EN/CN (.md/.docx/.pdf) +
    Point_by_Point_Response_PATTERNS-D-26-00361_EN (.md/.docx/.pdf)
"""
import pathlib
import re
import shutil
import pandas as pd
import win32com.client
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

HERE_DIR = pathlib.Path(__file__).resolve().parent
try:
    from gate import gate, canary_gate, retry_limit
    import gate as gate_mod
    gate_mod.pass_gate(str(HERE_DIR))
    gate(__file__)
except ImportError:
    def gate(*_a, **_kw): return None
    def canary_gate(fn, _d=""): return fn()
    def retry_limit(_n=2):
        def _dec(f): return f
        return _dec

BASE = pathlib.Path(r"D:\Papers\Robin_Nature_2026\BiB_work_2026-09-02")
ANAL = BASE / "GEN2_exec" / "analysis"
FIG_SRC = BASE / "GEN2_exec" / "figures_PATTERNS_v3_closedloop"
PKG = BASE / "STAR-Audit_PATTERNS_投稿包_v3.0_ClosedLoop"

REF_MS_DOCX = pathlib.Path(r"C:\Users\sheng\.claude\skills\manuscript-submission-docx-format\templates\reference_manuscript.docx")
REF_CL_DOCX = pathlib.Path(r"C:\Users\sheng\.claude\skills\manuscript-submission-docx-format\templates\reference_cover_letter.docx")


def copy_pkg_asset(src: pathlib.Path, dst: pathlib.Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        print(f"[skip] {dst.name} — 已存在，保留现有版本")
        return
    shutil.copy2(src, dst)


_SUP_O = "\x01"
_SUP_C = "\x02"
_SUB_O = "\x03"
_SUB_C = "\x04"
_LSET = "\x05"
_RSET = "\x06"


def clean_math_expr(expr: str) -> str:
    s = expr.strip()
    # 1. Protect escaped literal set braces \{ ... \}
    s = s.replace(r"\{", _LSET).replace(r"\}", _RSET)

    # 2. Strip LaTeX sizing delimiters FIRST (prevents \left -> \le + ft collision)
    s = s.replace(r"\left.", "").replace(r"\right.", "")
    s = re.sub(r"\\(?:left|right|bigl|bigr|Bigl|Bigr|big|Big)(?![A-Za-z])", "", s)

    # 3. Unwrap font/style macros and accents while grouping braces are intact
    s = s.replace(r"\mathcal{L}(\boldsymbol{\theta}, \gamma)", "L(θ, γ)")
    s = re.sub(r"\\mathcal\{([^{}]+)\}", r"\1", s)
    s = s.replace(r"\boldsymbol{\theta}", "θ").replace(r"\boldsymbol{\phi}", "ϕ")
    s = re.sub(r"\\boldsymbol\{([^{}]+)\}", r"\1", s)
    s = re.sub(r"\\mathbb\{([^{}]+)\}", r"\1", s)
    while re.search(r"\\(?:mathbf|mathrm|mathit|textbf|textit)\{([^{}]*)\}", s):
        s = re.sub(r"\\(?:mathbf|mathrm|mathit|textbf|textit)\{([^{}]*)\}", r"\1", s)
    s = s.replace(r"\text{--}", "–")
    while re.search(r"\\text\{([^{}]*)\}", s):
        s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    s = re.sub(
        r"\\begin\{bmatrix\}(.*?)\\end\{bmatrix\}",
        lambda m: "[" + m.group(1).replace(r"\\", "; ").replace("&", ",") + "]",
        s,
    )
    s = re.sub(r"\\hat\{\\gamma\}", "γ̂", s)
    s = re.sub(r"\\bar\{\\gamma\}", "γ̄", s)
    s = re.sub(r"\\hat\{\\beta\}", "β̂", s)
    s = re.sub(r"\\hat\{\\theta\}", "θ̂", s)
    s = re.sub(r"\\hat\{([A-Za-z0-9]+)\}", lambda m: m.group(1) + "\u0302", s)
    s = re.sub(r"\\tilde\{([A-Za-z0-9]+)\}", lambda m: m.group(1) + "\u0303", s)
    s = re.sub(r"\\bar\{([A-Za-z0-9]+)\}", lambda m: m.group(1) + "\u0304", s)

    # 4. Atomic LaTeX commands with (?![A-Za-z]) boundary guard (zero prefix collisions)
    s = re.sub(r"\\(cosh|sinh|tanh|sech|ln|log|min|max)(?=\\[A-Za-z])", r"\1 ", s)
    cmd_regex_map = [
        (r"\\qquad(?![A-Za-z])", "   "),
        (r"\\quad(?![A-Za-z])", "  "),
        (r"\\[,;!]", " "),
        (r"\\sum(?![A-Za-z])", "Σ"),
        (r"\\prod(?![A-Za-z])", "Π"),
        (r"\\partial(?![A-Za-z])", "∂"),
        (r"\\cosh(?![A-Za-z])", "cosh"),
        (r"\\sinh(?![A-Za-z])", "sinh"),
        (r"\\tanh(?![A-Za-z])", "tanh"),
        (r"\\sech(?![A-Za-z])", "sech"),
        (r"\\ln(?![A-Za-z])", "ln"),
        (r"\\log(?![A-Za-z])", "log"),
        (r"\\min(?![A-Za-z])", "min"),
        (r"\\max(?![A-Za-z])", "max"),
        (r"\\leq?(?![A-Za-z])", "≤"),
        (r"\\geq?(?![A-Za-z])", "≥"),
        (r"\\neq?(?![A-Za-z])", "≠"),
        (r"\\approx(?![A-Za-z])", "≈"),
        (r"\\sim(?![A-Za-z])", "∼"),
        (r"\\succ(?![A-Za-z])", "≻"),
        (r"\\prec(?![A-Za-z])", "≺"),
        (r"\\gg(?![A-Za-z])", "≫"),
        (r"\\ll(?![A-Za-z])", "≪"),
        (r"\\mid(?![A-Za-z])", "|"),
        (r"\\pm(?![A-Za-z])", "±"),
        (r"\\times(?![A-Za-z])", "×"),
        (r"\\cdot(?![A-Za-z])", "·"),
        (r"\\top(?![A-Za-z])", "T"),
        (r"\\to(?![A-Za-z])", " to "),
        (r"\\Rightarrow(?![A-Za-z])", "=>"),
        (r"\\infty(?![A-Za-z])", "∞"),
        (r"\\in(?![A-Za-z])", " ∈ "),
        (r"\\dots(?![A-Za-z])", "..."),
        (r"\\cdots(?![A-Za-z])", "..."),
        (r"\\gamma(?![A-Za-z])", "γ"),
        (r"\\theta(?![A-Za-z])", "θ"),
        (r"\\beta(?![A-Za-z])", "β"),
        (r"\\alpha(?![A-Za-z])", "α"),
        (r"\\lambda(?![A-Za-z])", "λ"),
        (r"\\sigma(?![A-Za-z])", "σ"),
        (r"\\tau(?![A-Za-z])", "τ"),
        (r"\\kappa(?![A-Za-z])", "κ"),
        (r"\\chi(?![A-Za-z])", "χ"),
        (r"\\Delta(?![A-Za-z])", "Δ"),
        (r"\\delta(?![A-Za-z])", "δ"),
        (r"\\varepsilon(?![A-Za-z])", "ε"),
        (r"\\epsilon(?![A-Za-z])", "ε"),
        (r"\\rho(?![A-Za-z])", "ρ"),
        (r"\\mu(?![A-Za-z])", "μ"),
        (r"\\pi(?![A-Za-z])", "π"),
        (r"\\phi(?![A-Za-z])", "ϕ"),
    ]
    for pat, rep in cmd_regex_map:
        s = re.sub(pat, rep, s)
    s = s.replace(r"\%", "%").replace(r"\*", "*").replace(r"\#", "#").replace(r"\|", "|")

    # 5. Convert superscripts/subscripts to non-ASCII sentinels (eliminates double-caret bug)
    s = re.sub(
        r"_\{([A-Za-z0-9]+)_\{?([A-Za-z0-9]+)\}?\}",
        lambda m: f"{_SUB_O}{m.group(1)}{m.group(2)}{_SUB_C}",
        s,
    )
    while re.search(r"\^\{([^{}]+)\}", s):
        s = re.sub(r"\^\{([^{}]+)\}", lambda m: f"{_SUP_O}{m.group(1).strip()}{_SUP_C}", s)
    while re.search(r"_\{([^{}]+)\}", s):
        s = re.sub(r"_\{([^{}]+)\}", lambda m: f"{_SUB_O}{m.group(1).strip()}{_SUB_C}", s)
    s = re.sub(r"\^([A-Za-z0-9+\-*#])", lambda m: f"{_SUP_O}{m.group(1)}{_SUP_C}", s)
    s = re.sub(r"_([A-Za-z0-9])(?![A-Za-z0-9])", lambda m: f"{_SUB_O}{m.group(1)}{_SUB_C}", s)

    # 6. Iteratively resolve innermost \binom, \frac, and \sqrt (now free of nested ^{}/_{} braces)
    while re.search(r"\\binom\{([^{}]+)\}\{([^{}]+)\}", s):
        s = re.sub(r"\\binom\{([^{}]+)\}\{([^{}]+)\}", r"C(\1, \2)", s)
    while re.search(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", s):
        s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1/\2)", s)
    while re.search(r"\\sqrt\{([^{}]+)\}", s):
        s = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", s)

    # 7. Strip residual grouping braces/backslashes and restore literal set braces
    s = s.replace("{", "").replace("}", "").replace("\\", "")
    s = s.replace(_LSET, "{").replace(_RSET, "}")
    return re.sub(r"\s+", " ", s).strip()


def sanitize_line_for_docx(line: str) -> str:
    txt = line
    txt = re.sub(r"\$\$([^\$]+)\$\$", lambda m: clean_math_expr(m.group(1)), txt)
    txt = re.sub(r"\$([^\$]+)\$", lambda m: clean_math_expr(m.group(1)), txt)
    txt = re.sub(r"`([^`]+)`", r"\1", txt)
    txt = txt.replace("\u2212", "–")
    txt = re.sub(
        r"[⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+",
        lambda m: _SUP_O + m.group(0).translate(str.maketrans("⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "+-0123456789")) + _SUP_C,
        txt,
    )
    txt = re.sub(
        r"[₊₋₀₁₂₃₄₅₆₇₈₉]+",
        lambda m: _SUB_O + m.group(0).translate(str.maketrans("₊₋₀₁₂₃₄₅₆₇₈₉", "+-0123456789")) + _SUB_C,
        txt,
    )
    return txt


_MD_TOKEN_RE = re.compile(r"(\*\*(?:[^*\n]|\*[^*\n]+\*)+\*\*|\*[^*\n]+\*)")
_SUPSUB_RE = re.compile(r"(\x01[^\x01\x02\n]+\x02|\x03[^\x03\x04\n]+\x04)")


def format_paragraph_locked(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p.paragraph_format.line_spacing = 2.0
    p.paragraph_format.alignment = align


def add_clean_runs(p, raw_text: str, east_asia_font: str = "SimSun", force_bold: bool = False, font_size_pt=None):
    txt = sanitize_line_for_docx(raw_text)
    AST_TOK = "\x00LITAST\x00"
    txt = txt.replace(r"\*", AST_TOK)
    # Protect any literal '*' inside superscript/subscript sentinels (e.g. ^{1,3,*}, ^{*}, 0.00120^*)
    txt = re.sub(
        r"\x01([^\x01\x02]*)\x02",
        lambda m: _SUP_O + m.group(1).replace("*", AST_TOK) + _SUP_C,
        txt,
    )
    txt = re.sub(
        r"\x03([^\x03\x04]*)\x04",
        lambda m: _SUB_O + m.group(1).replace("*", AST_TOK) + _SUB_C,
        txt,
    )
    txt = re.sub(r"\(\*\)", f"({AST_TOK})", txt)
    # Match standalone numeric significance stars (e.g. 0.012*), NEVER italicized gene symbols ending in a digit (*ABCA1*, *STMN2*)
    txt = re.sub(r"(?<![A-Za-z0-9\*])(\d+(?:\.\d+)?)\*(?!\*)", rf"\1{AST_TOK}", txt)
    txt = re.sub(r"(?<!\*)\*(?=\s*(?:Correspondence|通讯作者|Corresponding|Lead|p\s*[<≤=]))", AST_TOK, txt)

    def emit_leaf(chunk: str, b_flag: bool, i_flag: bool):
        if not chunk:
            return
        for sp in _SUPSUB_RE.split(chunk):
            if not sp:
                continue
            is_sup = sp.startswith(_SUP_O) and sp.endswith(_SUP_C) and len(sp) > 2
            is_sub = sp.startswith(_SUB_O) and sp.endswith(_SUB_C) and len(sp) > 2
            val = sp[1:-1] if (is_sup or is_sub) else sp
            val = val.replace("*", "").replace(AST_TOK, "*")
            if not val:
                continue
            r = p.add_run(val)
            r.bold = bool(b_flag or force_bold)
            r.italic = bool(i_flag)
            if is_sup:
                r.font.superscript = True
            if is_sub:
                r.font.subscript = True
            r.font.name = "Times New Roman"
            r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), east_asia_font)
            if font_size_pt is not None:
                r.font.size = Pt(font_size_pt)

    for tok in _MD_TOKEN_RE.split(txt):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            inner = tok[2:-2]
            for ip in re.split(r"(\*[^*\n]+\*)", inner):
                if not ip:
                    continue
                if ip.startswith("*") and ip.endswith("*") and len(ip) > 2:
                    emit_leaf(ip[1:-1], True, True)
                else:
                    emit_leaf(ip, True, False)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            emit_leaf(tok[1:-1], False, True)
        else:
            emit_leaf(tok, False, False)


def assert_zero_garble(docx_path: pathlib.Path):
    d = Document(str(docx_path))
    all_paras = list(d.paragraphs) + [p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]
    full_txt = "\n".join(p.text for p in all_paras)
    assert "$" not in full_txt, f"Raw '$' leaked in {docx_path.name}"
    assert not any(ch in full_txt for ch in (_SUP_O, _SUP_C, _SUB_O, _SUB_C, _LSET, _RSET)), (
        f"Unresolved supsub sentinel leaked in {docx_path.name}"
    )
    bs_hits = re.findall(r"\\[a-zA-Z\*]+", full_txt)
    assert not bs_hits, f"Raw backslash command leaked in {docx_path.name}: {bs_hits[:5]}"
    caret_hits = re.findall(r"[\^`]", full_txt)
    assert not caret_hits, f"Raw caret/backtick leaked in {docx_path.name}: {caret_hits[:5]}"
    # Allow balanced discrete numeric/symbol set literals like {0, 0.5, 1.0}, forbid any other { or }
    txt_no_sets = re.sub(r"\{[0-9A-Za-z.,%\s+\-–/]+\}", "", full_txt)
    brace_hits = re.findall(r"[\{\}]", txt_no_sets)
    assert not brace_hits, f"Raw LaTeX braces leaked in {docx_path.name}: {brace_hits[:5]}"
    assert "≤ft" not in full_txt and "≥ft" not in full_txt, f"LaTeX \\left prefix corruption in {docx_path.name}"
    hdr_hits = re.findall(r"(?m)^#+\s", full_txt)
    assert not hdr_hits, f"Raw '#' heading leaked in {docx_path.name}: {hdr_hits[:5]}"
    md_bold = re.findall(r"\*\*", full_txt)
    assert not md_bold, f"Unrendered '**' leaked in {docx_path.name}"
    gene_ast = re.findall(r"\b[A-Za-z]{2,}[0-9]+\*", full_txt)
    assert not gene_ast, f"Broken italic gene asterisk leaked in {docx_path.name}: {gene_ast[:5]}"
    assert "[[B5:" not in full_txt and "[[DATE]]" not in full_txt, f"Unfilled placeholder leaked in {docx_path.name}"
    # Validate all superscript/subscript runs for runaway prose or split 10^-22 exponents
    for p_idx, p in enumerate(all_paras):
        runs = p.runs
        for r_idx, r in enumerate(runs):
            rt = r.text or ""
            if not rt:
                continue
            if r.font.superscript or r.font.subscript:
                kind = "SUP" if r.font.superscript else "SUB"
                assert len(rt) <= 24, f"Runaway {kind} ({len(rt)} chars) in {docx_path.name} P{p_idx}: {rt!r}"
                assert not re.search(r"[.;:!?。；：！？]|,\s+[A-Z]|[\u4e00-\u9fff]", rt), (
                    f"Prose/author leaked into {kind} in {docx_path.name} P{p_idx}: {rt!r}"
                )
            if r.font.superscript and rt in ("-", "+") and r_idx > 0 and r_idx + 1 < len(runs):
                prev_t = runs[r_idx - 1].text or ""
                next_r = runs[r_idx + 1]
                next_t = next_r.text or ""
                if prev_t.endswith("10") and re.match(r"^\d", next_t) and not next_r.font.superscript:
                    raise AssertionError(
                        f"Split scientific exponent 10^{rt}{next_t[:6]} in {docx_path.name} P{p_idx}"
                    )


def render_md_to_docx(md_path: pathlib.Path, out_docx: pathlib.Path, ref_docx: pathlib.Path, embed_fig_map: dict = None, is_cover_letter: bool = False):
    doc = Document(str(ref_docx)) if ref_docx.exists() else Document()
    for tbl in list(doc.tables):
        tbl._element.getparent().remove(tbl._element)
    for p in list(doc.paragraphs):
        p._element.getparent().remove(p._element)

    lines = md_path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s or s == "---":
            i += 1
            continue

        if s.startswith("|") and s.endswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows_parsed = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.match(r"^[:\-]+$", c) for c in cells if c):
                    continue
                rows_parsed.append(cells)
            if rows_parsed:
                n_cols = max(len(r) for r in rows_parsed)
                wtbl = doc.add_table(rows=len(rows_parsed), cols=n_cols)
                if "Table Grid" in [st.name for st in doc.styles]:
                    wtbl.style = "Table Grid"
                for r_idx, r_cells in enumerate(rows_parsed):
                    for c_idx in range(n_cols):
                        val = r_cells[c_idx] if c_idx < len(r_cells) else ""
                        cp = wtbl.cell(r_idx, c_idx).paragraphs[0]
                        cp.text = ""
                        cp.paragraph_format.line_spacing = 1.15
                        cp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
                        add_clean_runs(cp, val, force_bold=(r_idx == 0), font_size_pt=8.5)
            continue

        if embed_fig_map and s in embed_fig_map:
            img_p = embed_fig_map[s]
            if img_p.exists():
                pic_para = doc.add_paragraph()
                format_paragraph_locked(pic_para, align=WD_ALIGN_PARAGRAPH.CENTER)
                pic_para.add_run().add_picture(str(img_p), width=Inches(6.2))
            i += 1
            continue

        m_h = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m_h:
            lvl = min(len(m_h.group(1)), 3)
            h_txt = m_h.group(2).strip()
            sname = f"Heading {lvl}"
            p = doc.add_paragraph(style=sname if sname in [st.name for st in doc.styles] else None)
            format_paragraph_locked(p)
            add_clean_runs(p, h_txt, force_bold=True)
            i += 1
            continue

        if s.startswith("- "):
            s_clean = "• " + s[2:].strip()
        elif s.startswith("> "):
            s_clean = s[2:].strip()
        else:
            s_clean = s

        bstyle = "Body Text" if (is_cover_letter and "Body Text" in [st.name for st in doc.styles]) else None
        p = doc.add_paragraph(style=bstyle)
        format_paragraph_locked(p)
        add_clean_runs(p, s_clean)
        i += 1

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))
    assert_zero_garble(out_docx)
    print(f"Saved & verified zero-garble DOCX -> {out_docx}")


@retry_limit(2)
def main():
    en_md = PKG / "01_Manuscript" / "Manuscript_Patterns_v3.0_submission_EN.md"
    zh_md = PKG / "01_Manuscript" / "Manuscript_Patterns_v3.0_CN_review.md"
    si_md = PKG / "03_Supplemental" / "Supplemental_Information_Patterns_v3.0_EN.md"
    cl_en_md = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.0_submission_EN.md"
    cl_zh_md = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.0_CN_review.md"
    resp_md = PKG / "05_Cover_Letter_and_Response" / "Point_by_Point_Response_PATTERNS-D-26-00361_EN.md"

    canary_gate(lambda: en_md.exists() and zh_md.exists() and si_md.exists(), "Verify final Patterns EN/ZH/SI markdowns exist")

    # 1. Copy Main Figures 1-6 & Supplemental Figures S1-S4 (skip-if-exists per Rule 03)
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
    ]
    for stem in supp_stems:
        for ext in [".pdf", ".png", ".svg"]:
            src = FIG_SRC / f"{stem}{ext}"
            assert src.exists(), f"Missing supplemental figure asset: {src}"
            copy_pkg_asset(src, PKG / "03_Supplemental" / f"{stem}{ext}")

    # Copy audit spreadsheets & offline demo
    shutil.copy2(ANAL / "expert_audit_tier2_100_annotated.csv", PKG / "04_Source_Data_and_Tables" / "expert_audit_tier2_100_annotated.csv")
    shutil.copy2(ANAL / "expert_audit_nli_100_annotated.csv", PKG / "04_Source_Data_and_Tables" / "expert_audit_nli_100_annotated.csv")
    shutil.copy2(BASE / "GEN2_exec" / "data" / "block5_closedloop" / "block5_prospective_240slots_verified.csv",
                 PKG / "04_Source_Data_and_Tables" / "block5_prospective_240slots_verified.csv")
    shutil.copy2(BASE / "GEN2_exec" / "star_audit_demo.py", PKG / "04_Source_Data_and_Tables" / "star_audit_demo.py")

    # 2. Render all DOCX deliverables
    render_md_to_docx(en_md, PKG / "01_Manuscript" / "Manuscript_Patterns_v3.0_submission_EN.docx", REF_MS_DOCX)
    render_md_to_docx(zh_md, PKG / "01_Manuscript" / "Manuscript_Patterns_v3.0_CN_review.docx", REF_MS_DOCX)

    merged_md_txt = en_md.read_text(encoding="utf-8")
    for idx in range(1, 7):
        merged_md_txt = merged_md_txt.replace(f"**Figure {idx}.", f"[EMBED_MAIN_FIG_{idx}]\n\n**Figure {idx}.", 1)
    tmp_merged_md = ANAL / "_tmp_merged_patterns_en.md"
    tmp_merged_md.write_text(merged_md_txt, encoding="utf-8")
    main_embed_map = {
        f"[EMBED_MAIN_FIG_{idx}]": PKG / "02_Figures_Main" / f"{stem}.png"
        for idx, stem in enumerate(main_fig_stems, 1)
    }
    merged_docx = PKG / "01_Manuscript" / "Merged_Review_With_Figures_Patterns_v3.0_EN.docx"
    render_md_to_docx(tmp_merged_md, merged_docx, REF_MS_DOCX, embed_fig_map=main_embed_map)
    tmp_merged_md.unlink(missing_ok=True)

    si_embed_map = {
        f"[EMBED_SUPP_FIG_{idx}]": PKG / "03_Supplemental" / f"{stem}.png"
        for idx, stem in enumerate(supp_stems, 1)
    }
    si_docx = PKG / "03_Supplemental" / "Document_S1_Supplemental_Information_Patterns_v3.0_EN.docx"
    render_md_to_docx(si_md, si_docx, REF_MS_DOCX, embed_fig_map=si_embed_map)

    cl_en_docx = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.0_submission_EN.docx"
    cl_zh_docx = PKG / "05_Cover_Letter_and_Response" / "Cover_Letter_Patterns_v3.0_CN_review.docx"
    resp_docx = PKG / "05_Cover_Letter_and_Response" / "Point_by_Point_Response_PATTERNS-D-26-00361_EN.docx"
    render_md_to_docx(cl_en_md, cl_en_docx, REF_CL_DOCX, is_cover_letter=True)
    render_md_to_docx(cl_zh_md, cl_zh_docx, REF_CL_DOCX, is_cover_letter=True)
    render_md_to_docx(resp_md, resp_docx, REF_CL_DOCX, is_cover_letter=True)

    en_txt = en_md.read_text(encoding="utf-8")
    if "## Tables" in en_txt:
        title_line = en_txt.splitlines()[0].lstrip("# ").strip()
        tbl_sec = f"# {title_line} — Main Tables 1–2\n\n## Tables\n" + en_txt.split("## Tables", 1)[1]
        tbl_tmp = ANAL / "_tmp_tables_patterns.md"
        tbl_tmp.write_text(tbl_sec, encoding="utf-8")
        render_md_to_docx(tbl_tmp, PKG / "04_Source_Data_and_Tables" / "Tables_1_to_2_Patterns_v3.0.docx", REF_MS_DOCX)
        tbl_tmp.unlink(missing_ok=True)

    # 3. Export Word-COM PDFs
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
