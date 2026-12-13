from gate import gate, canary_gate, retry_limit

import difflib
import os
import pathlib
import re
import subprocess
import docx
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Pt
import gate as gate_mod

HERE = pathlib.Path(__file__).resolve().parent
gate_mod.pass_gate(str(HERE))
gate(__file__)

BASE = HERE.parent.parent
PKG_MS = BASE / "STAR-Audit_PATTERNS_投稿包_v3.1_Streamlined" / "01_Manuscript"
REV_DIR = BASE / "_reviews" / "20261213_patterns_v31_t1_r4_r5_polish"
GIT_CLONE = pathlib.Path(r"C:\Users\sheng\AppData\Local\Temp\sdl_damd_patterns_v3")


def atomic_tokens(text: str):
    return re.findall(r"[A-Za-z0-9_.\-+%]+|\s+|.", text, flags=re.DOTALL)


def ref_key(ref_line: str) -> str:
    m_doi = re.search(r"DOI:(\S+)", ref_line, re.I)
    if m_doi:
        return m_doi.group(1).rstrip(".").lower()
    body = re.sub(r"^\d+\.\s*", "", ref_line).strip()
    return body[:80].lower()


def add_diff_runs(para, old_text: str, new_text: str):
    if old_text == new_text:
        para.add_run(new_text)
        return
    a = atomic_tokens(old_text)
    b = atomic_tokens(new_text)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
        for tok in b[j1:j2]:
            run = para.add_run(tok)
            if tag in ("replace", "insert") and not tok.isspace():
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW


@retry_limit(2)
def main():
    new_md = PKG_MS / "Manuscript_Patterns_v3.1_submission_EN.md"
    canary_gate(lambda: new_md.is_file() and GIT_CLONE.is_dir(), "Verify post-R5 manuscript and git baseline clone exist")

    old_blob = subprocess.check_output(
        ["git", "-C", str(GIT_CLONE), "show", "dab3d85:BiB_work_2026-09-02/MANUSCRIPT_PATTERNS_v3.1_Streamlined.md"],
        text=True,
        encoding="utf-8",
    )
    new_blob = new_md.read_text(encoding="utf-8")

    old_pre, old_refs = (old_blob.split("\n## References\n", 1) + [""])[:2]
    new_pre, new_refs = (new_blob.split("\n## References\n", 1) + [""])[:2]
    old_refs_only, old_post = (old_refs.split("\n## Figure titles and legends\n", 1) + [""])[:2]
    new_refs_only, new_post = (new_refs.split("\n## Figure titles and legends\n", 1) + [""])[:2]

    doc = docx.Document()
    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = Pt(10.5)

    hdr = doc.add_paragraph()
    r0 = hdr.add_run(
        "[Round-4 (S4.5) + Round-5 (S4.8) Atomic Word-Level Highlighted Comparison Edition — "
        "Yellow marks additions/refinements relative to pre-polish v3.1 baseline dab3d85; "
        "official clean submission file in 01_Manuscript/ has 0 highlights]"
    )
    r0.bold = True

    def emit_section_diff(old_sec: str, new_sec: str):
        old_paras = [p.strip() for p in re.split(r"\n\s*\n", old_sec) if p.strip()]
        new_paras = [p.strip() for p in re.split(r"\n\s*\n", new_sec) if p.strip()]
        sm_p = difflib.SequenceMatcher(
            a=[p[:48] for p in old_paras],
            b=[p[:48] for p in new_paras],
            autojunk=False,
        )
        for tag, i1, i2, j1, j2 in sm_p.get_opcodes():
            if tag == "equal":
                for op, np_ in zip(old_paras[i1:i2], new_paras[j1:j2]):
                    p_el = doc.add_paragraph()
                    add_diff_runs(p_el, op, np_)
            elif tag == "replace":
                old_chunk = old_paras[i1:i2]
                new_chunk = new_paras[j1:j2]
                for idx, np_ in enumerate(new_chunk):
                    p_el = doc.add_paragraph()
                    if idx < len(old_chunk):
                        add_diff_runs(p_el, old_chunk[idx], np_)
                    else:
                        # Match against concatenated old chunk so split paragraphs only highlight true word changes
                        add_diff_runs(p_el, "\n".join(old_chunk), np_)
            elif tag == "insert":
                for np_ in new_paras[j1:j2]:
                    p_el = doc.add_paragraph()
                    add_diff_runs(p_el, "", np_)

    emit_section_diff(old_pre, new_pre)

    # References aligned by DOI / Title key (per R5 Module 7.3)
    p_rh = doc.add_paragraph()
    p_rh.add_run("## References").bold = True
    old_ref_map = {}
    for ln in old_refs_only.splitlines():
        ln = ln.strip()
        if re.match(r"^\d+\.\s+", ln):
            old_ref_map[ref_key(ln)] = ln

    for ln in new_refs_only.splitlines():
        ln = ln.strip()
        if not re.match(r"^\d+\.\s+", ln):
            continue
        k = ref_key(ln)
        p_r = doc.add_paragraph()
        if k in old_ref_map:
            old_ln = old_ref_map[k]
            old_num, old_rest = old_ln.split(". ", 1)
            new_num, new_rest = ln.split(". ", 1)
            r_num = p_r.add_run(new_num + ". ")
            if old_num != new_num:
                r_num.font.highlight_color = WD_COLOR_INDEX.YELLOW
            add_diff_runs(p_r, old_rest, new_rest)
        else:
            add_diff_runs(p_r, "", ln)

    if new_post:
        emit_section_diff("## Figure titles and legends\n" + old_post, "## Figure titles and legends\n" + new_post)

    REV_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REV_DIR / "Manuscript_Patterns_v3.1_EN_R4R5_Highlighted_Diff.docx"
    try:
        doc.save(str(out_path))
    except PermissionError:
        out_path = REV_DIR / "Manuscript_Patterns_v3.1_EN_R4R5_Highlighted_Diff_alt.docx"
        doc.save(str(out_path))
    print(f"Saved atomic R4+R5 highlighted diff DOCX -> {out_path}")


if __name__ == "__main__":
    main()
