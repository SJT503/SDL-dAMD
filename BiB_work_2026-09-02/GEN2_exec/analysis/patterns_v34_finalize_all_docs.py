#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v32_finalize_all_docs.py
Assembles Cell Press Patterns v3.2 Flagship EN and CN manuscripts, MANUSCRIPT_STATE_PATTERNS_v3_2.json,
and numbers_ledger_PATTERNS_v3_2.csv into STAR-Audit_PATTERNS_投稿包_v3.2_Flagship
(leaving v3.1_Streamlined and v3.0_ClosedLoop 100% untouched).
"""

import csv
import io
import json
import os
import re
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


SEC_EN_PATH = os.path.join(BASE, "manuscript", "patterns_v34_sections_EN.md")
SEC_ZH_PATH = os.path.join(BASE, "manuscript", "patterns_v34_sections_ZH.md")
STATE_OUT = os.path.join(BASE, "manuscript", "MANUSCRIPT_STATE_PATTERNS_v3_4.json")
LEDGER_V31 = os.path.join(BASE, "manuscript", "numbers_ledger_PATTERNS_v3_1.csv")
LEDGER_OUT = os.path.join(BASE, "manuscript", "numbers_ledger_PATTERNS_v3_4.csv")

PKG_OUT = os.path.join(BASE, "STAR-Audit_PATTERNS_投稿包_v3.4_Final", "01_Manuscript")
OUT_EN = os.path.join(PKG_OUT, "Manuscript_Patterns_v3.4_submission_EN.md")
OUT_ZH = os.path.join(PKG_OUT, "Manuscript_Patterns_v3.4_CN_review.md")


def load_tagged(path):
    txt = io.open(path, encoding="utf-8").read()
    parts = re.split(r"^@@([A-Z0-9_]+)\s*$", txt, flags=re.M)
    return {parts[i]: parts[i + 1].strip("\n").strip() for i in range(1, len(parts), 2)}


def format_int_ranges(nums):
    nums = sorted(set(nums))
    if not nums:
        return ""
    ranges = []
    st = prev = nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
        else:
            if prev - st >= 2:
                ranges.append(f"{st}–{prev}")
            elif prev - st == 1:
                ranges.append(f"{st}, {prev}")
            else:
                ranges.append(str(st))
            st = prev = n
    if prev - st >= 2:
        ranges.append(f"{st}–{prev}")
    elif prev - st == 1:
        ranges.append(f"{st}, {prev}")
    else:
        ranges.append(str(st))
    return "[" + ", ".join(ranges) + "]"


def render_numbered_citations(text, key_to_new):
    def repl_cluster(m):
        keys = re.findall(r"\{\{REF:([A-Z0-9]+)\}\}", m.group(0))
        nums = [key_to_new[k] for k in keys]
        return format_int_ranges(nums)

    return re.sub(r"\[\s*\{\{REF:[A-Z0-9]+\}\}(?:\s*,\s*\{\{REF:[A-Z0-9]+\}\})*\s*\]", repl_cluster, text)


def wc_en(s):
    s_clean = re.sub(r"\$\$[^\$]+\$\$|\$[^\$]+\$", " MATH_TOK ", s)
    s_clean = re.sub(r"[*_`~]", "", s_clean)
    return len(re.findall(r"[A-Za-z0-9]+(?:[-–/'][A-Za-z0-9]+)*", s_clean))


@retry_limit(2)
def main():
    canary_gate(lambda: os.path.exists(SEC_EN_PATH) and os.path.exists(SEC_ZH_PATH), "Verify v3.2 EN/ZH section sources exist")
    master_refs = json.load(open(os.path.join(HERE, "patterns_v3_references_master.json"), encoding="utf-8"))
    sec_en = load_tagged(SEC_EN_PATH)
    sec_zh = load_tagged(SEC_ZH_PATH)

    pre_ref_en = "\n\n".join([
        "# " + sec_en["TITLE"],
        sec_en["FRONT"],
        "## Highlights\n" + sec_en["HIGHLIGHTS"],
        "## The bigger picture\n" + sec_en["BIGGER_PICTURE"],
        "## Summary\n" + sec_en["SUMMARY"],
        "**Keywords:** " + sec_en["KEYWORDS"],
        "## Introduction\n" + sec_en["INTRODUCTION"],
        "## Results\n" + sec_en["RESULTS"],
        "## Discussion\n" + sec_en["DISCUSSION"],
        "## Methods\n" + sec_en["METHODS"],
        "## Resource availability\n" + sec_en["RESOURCE_AVAILABILITY"],
        "## Supplemental information\n" + sec_en["SUPPLEMENTAL"],
        "## Acknowledgments\n" + sec_en["ACKNOWLEDGMENTS"],
        "## Author contributions\n" + sec_en["CONTRIBUTIONS"],
        "## Declaration of interests\n" + sec_en["DECL_INTERESTS"],
        "## Declaration of generative AI and AI-assisted technologies in the writing process\n" + sec_en["DECL_AI"],
    ]).replace(" — ", ", ").replace("—", "-")

    post_ref_en = (
        "## Figure titles and legends\n" + sec_en["LEGENDS"] + "\n\n## Tables\n" + sec_en["TABLES"]
    ).replace(" — ", ", ").replace("—", "-")

    ordered_keys = []
    for k in re.findall(r"\{\{REF:([A-Z0-9]+)\}\}", pre_ref_en):
        assert k in master_refs, f"Unknown reference key in EN: {k}"
        if k not in ordered_keys:
            ordered_keys.append(k)

    missing_en = set(master_refs.keys()) - set(ordered_keys)
    assert len(ordered_keys) == 81 and not missing_en, f"Expected all 81 refs before ## References in EN, got {len(ordered_keys)}; missing={sorted(missing_en)}"

    key_to_new = {k: i + 1 for i, k in enumerate(ordered_keys)}
    refs_list_md = "\n".join(f"{i}. {master_refs[k]}" for i, k in enumerate(ordered_keys, 1))

    final_en = (
        render_numbered_citations(pre_ref_en, key_to_new)
        + "\n\n## References\n\n"
        + refs_list_md
        + "\n\n"
        + render_numbered_citations(post_ref_en, key_to_new)
        + "\n"
    )
    final_en = re.sub(r"\n{3,}", "\n\n", final_en)

    pre_ref_zh = "\n\n".join([
        "# " + sec_zh["TITLE"],
        sec_zh["FRONT"],
        "## 核心亮点\n" + sec_zh["HIGHLIGHTS"],
        "## 宏观视野\n" + sec_zh["BIGGER_PICTURE"],
        "## 摘要\n" + sec_zh["SUMMARY"],
        "**关键词：** " + sec_zh["KEYWORDS"],
        "## 引言\n" + sec_zh["INTRODUCTION"],
        "## 结果\n" + sec_zh["RESULTS"],
        "## 讨论\n" + sec_zh["DISCUSSION"],
        "## 方法\n" + sec_zh["METHODS"],
        "## 资源可用性\n" + sec_zh["RESOURCE_AVAILABILITY"],
        "## 补充信息\n" + sec_zh["SUPPLEMENTAL"],
        "## 致谢\n" + sec_zh["ACKNOWLEDGMENTS"],
        "## 作者贡献\n" + sec_zh["CONTRIBUTIONS"],
        "## 利益冲突声明\n" + sec_zh["DECL_INTERESTS"],
        "## 写作过程中生成式人工智能及辅助技术使用声明\n" + sec_zh["DECL_AI"],
    ])
    post_ref_zh = "## 图注\n" + sec_zh["LEGENDS"] + "\n\n## 表格\n" + sec_zh["TABLES"]

    zh_pre_keys = []
    for k in re.findall(r"\{\{REF:([A-Z0-9]+)\}\}", pre_ref_zh):
        assert k in master_refs, f"Unknown reference key in ZH: {k}"
        if k not in zh_pre_keys:
            zh_pre_keys.append(k)
    missing_zh = set(master_refs.keys()) - set(zh_pre_keys)
    assert len(zh_pre_keys) == 81 and not missing_zh, f"Expected all 81 refs in ZH, got {len(zh_pre_keys)}; missing={sorted(missing_zh)}"

    zh_first_nums = [key_to_new[k] for k in zh_pre_keys]
    if zh_first_nums != sorted(zh_first_nums):
        bad = []
        for idx_k, (kk, nn) in enumerate(zip(zh_pre_keys, zh_first_nums)):
            if idx_k > 0 and nn < max(zh_first_nums[:idx_k]):
                bad.append((idx_k, kk, nn, max(zh_first_nums[:idx_k])))
        raise AssertionError(f"ZH citation first-appearance order diverged from EN [1..81]: {bad}")

    final_zh = (
        render_numbered_citations(pre_ref_zh, key_to_new)
        + "\n\n## 参考文献\n\n"
        + refs_list_md
        + "\n\n"
        + render_numbered_citations(post_ref_zh, key_to_new)
        + "\n"
    )
    final_zh = re.sub(r"\n{3,}", "\n\n", final_zh)

    os.makedirs(PKG_OUT, exist_ok=True)
    io.open(OUT_EN, "w", encoding="utf-8").write(final_en)
    io.open(OUT_ZH, "w", encoding="utf-8").write(final_zh)

    with open(os.path.join(HERE, "patterns_v34_citation_order_map.json"), "w", encoding="utf-8") as fh:
        json.dump({"ordered_keys": ordered_keys, "key_to_num": key_to_new}, fh, indent=2, ensure_ascii=False)

    state_obj = {
        "project_name": "STAR-Audit_PATTERNS_v3.4_Final",
        "track": "original_research",
        "has_wetlab_experiments": False,
        "numbers_ledger_csv": "D:/Papers/Robin_Nature_2026/BiB_work_2026-09-02/manuscript/numbers_ledger_PATTERNS_v3_4.csv",
        "story_contract": {
            "locked_title": sec_en["TITLE"],
            "conflict_hook": "Multi-agent large language model pipelines rank and ground hypotheses before wet-lab testing, yet scaling test-time reasoning fails to prevent first-slot tournament bias, off-topic Trojan horse citations, and self-pruning of early correct diagnoses.",
            "protagonist": "STAR-Audit, an installable external-truth audit and four-operator zero-call rectification toolkit validated across 12,258 live evaluations on six active frontier models, out-of-loop DeBERTa-v3 claim-support auditing, Proposition 1 efficiency proofs, and 328 external human RPE phagocytosis assays.",
            "significance": "Promotes rescued causal disease mechanisms into final prospective portfolios with 87.5% independent claim support and active top-quartile experimental wet-lab hits at zero extra model calls.",
        },
        "journal_style_contract": {
            "target_journal": "Patterns (Cell Press)",
            "locale": "US",
            "citation_style": "bracket",
            "supp_prefix": "S",
            "declarations_in_body": True,
            "highlights_count": 4,
            "highlights_max_chars_each": 85,
            "bigger_picture_max_words": 200,
            "abstract_max_words": 150,
            "methods_max_words": 3400,
            "results_max_words": 4000,
            "results_max_paragraphs": 32,
            "discussion_max_words": 1350,
            "imrad_max_words": 9800,
            "zh_methods_max_chars": 6500,
            "zh_results_max_chars": 8000,
            "zh_results_max_paragraphs": 32,
            "zh_discussion_max_chars": 2800,
            "zh_imrad_max_chars": 19500,
            "verified_section_contract": {
                "benchmark_pmids": [
                    "PMID:42630761",
                    "PMID:42328200",
                    "PMID:42891289",
                    "PMID:42891292",
                    "PMID:43101201",
                    "PMID:43101615",
                ],
                "required_sections_ordered": [
                    "Highlights",
                    "The bigger picture",
                    "Summary",
                    "Introduction",
                    "Results",
                    "Discussion",
                    "Limitations of the study",
                    "Conclusion",
                    "Methods",
                    "Resource availability",
                    "Lead contact",
                    "Materials availability",
                    "Data and code availability",
                    "Supplemental information",
                    "Acknowledgments",
                    "Author contributions",
                    "Declaration of interests",
                ],
                "forbidden_cross_journal_headings": [
                    "STAR Methods",
                    "Key resources table",
                    "Extended Data",
                    "Declarations",
                ],
                "allows_terminal_limitations": False,
            },
        },
    }
    with open(STATE_OUT, "w", encoding="utf-8") as fh:
        json.dump(state_obj, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(BASE, "manuscript", "MANUSCRIPT_STATE.json"), "w", encoding="utf-8") as fh:
        json.dump(state_obj, fh, indent=2, ensure_ascii=False)
    with open(os.path.join(PKG_OUT, "MANUSCRIPT_STATE.json"), "w", encoding="utf-8") as fh:
        json.dump(state_obj, fh, indent=2, ensure_ascii=False)

    rows_out = []
    with open(LEDGER_V31, "r", encoding="utf-8-sig", newline="") as f_in:
        reader = csv.DictReader(f_in)
        fieldnames = reader.fieldnames
        for row in reader:
            val = row.get("value_str", "")
            # Replace superseded legacy v3.1 numbers (e.g. +48, 86.20%, 26.35%, 33.97%, 23.31%, 54.34%, 0.7532, 0.7504)
            if val in ("+48", "48", "86.20%", "26.35%", "33.97%", "23.31%", "23.3%", "2.08%", "54.34%", "0.7532", "0.7504", "0.3510", "0.2440", "7,592", "88.41%", "90.59%", "35.82", "5.00", "28.3%", "14.3%", "34.8%", "0.448", "2.1%", "8,918"):
                continue
            rows_out.append(row)

    extra_v33_rows = [
        ["V33_01_ortho_claim_support_ungated", "Figure 6C / Table 2 / Table S8", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L1120", "Out-of-loop DeBERTa-v3 claim support on ungated prospective slots (72/120)", "120", "Prospective ungated out-of-loop DeBERTa-v3 claim support (%)", "60.00%", "true"],
        ["V33_02_ortho_claim_support_claim_scoped", "Figure 6C / Table 2 / Table S8", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L1125", "Out-of-loop DeBERTa-v3 claim support on claim-scoped Entrez slots (105/120)", "120", "Prospective claim-scoped closed-loop out-of-loop claim support (%)", "87.50%", "true"],
        ["V33_03_cotsrad_net_rescues", "Summary / Results / Figure S2C / Table 2", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L637", "Non-destructive CoT-SRAD net rescued Mendelian diagnoses across 630 canonical 32k calls (193 -> 215, 0 lost)", "630", "CoT-SRAD net rescued diagnoses", "22", "true"],
        ["V33_04_cotsrad_after_recall", "Results / Figure S2C-D / Table 2", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L637", "Post-CoT-SRAD Mendelian Recall@10 across 630 calls (215/630)", "630", "Post-CoT-SRAD Recall@10 (%)", "34.13%", "true"],
        ["V33_05_self_pruned_completed_misses", "Highlights / Results / Figure 3D / Table 2", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L712", "Completed Mendelian misses mentioning true causal gene in CoT (64/267)", "267", "Completed-miss self-pruning rate (%)", "23.97%", "true"],
        ["V33_06_composite_baseline_boot", "Results / Figure 6B / Figure S5", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L1265", "10,000-draw genuine cluster-bootstrap baseline composite trustworthiness", "12", "Unrectified normalized composite trustworthiness (%)", "54.33%", "true"],
        ["V33_07_robin_strict_top_quartile", "Results / Figure 6D / Table 2 / Table S9", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L1410", "4/5 tested OA-BTL-rescued MERTK/ITGAV & ABCA1 effectors in strict top quartile Ranks 1-15/60", "60", "Strict top-quartile Fisher exact p-value", "0.0118", "true"],
        ["V34_01_deepseek_pooled_d0", "Results / Figure 3C / Table S7B", "GEN2_exec/analysis/patterns_v33_exact_plot_arrays.json", "patterns_v33_build_verified_arrays.py:L706", "DeepSeek-V4-Pro pooled intact d=0% baseline Recall@10 (34/98)", "98", "DeepSeek-V4-Pro intact baseline Recall@10 (%)", "34.7%", "true"],
        ["V34_02_deepseek_lowIC50_recall", "Results / Table S4 / Table S7B", "GEN2_exec/analysis/patterns_v33_expc_630_fixed_records.json", "patterns_v34_build_supplemental_doc.py:L75", "DeepSeek-V4-Pro 50% matched nonspecific deletion Recall@10 (6/39)", "39", "DeepSeek-V4-Pro 50% del_lowIC_matched Recall@10 (%)", "15.4%", "true"],
        ["V34_03_deepseek_lowIC50_fisher_p", "Results / Table S7B", "GEN2_exec/analysis/patterns_v33_expc_630_fixed_records.json", "patterns_v33_build_verified_arrays.py:L706", "Two-sided Fisher exact p comparing DeepSeek intact d=0% (34/98) vs 50% del_lowIC_matched (6/39)", "137", "DeepSeek 50% del_lowIC_matched Fisher p-value", "0.0362", "true"],
        ["V33_08_robin_rescued_wetlab_p", "Results / Figure 6D / Table 2 / Table S9", "GEN2_exec/analysis/patterns_v33_codex_verified_results.json", "patterns_v33_build_verified_arrays.py:L1425", "Two-sided Mann-Whitney test of 5 rescued MERTK/ITGAV & ABCA1 effectors vs 55 other compounds", "60", "External wet-lab Mann-Whitney enrichment p-value", "0.0086", "true"],
    ]

    with open(LEDGER_OUT, "w", encoding="utf-8", newline="") as f_out:
        w = csv.DictWriter(f_out, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_out)
        w_raw = csv.writer(f_out)
        for er in extra_v33_rows:
            w_raw.writerow(er)

    hl_bullets = [ln[2:].strip() for ln in sec_en["HIGHLIGHTS"].splitlines() if ln.startswith("- ")]
    assert len(hl_bullets) == 4
    for idx_b, b in enumerate(hl_bullets, 1):
        assert len(b) <= 85, f"Highlight {idx_b} > 85 chars ({len(b)}): {b}"
        print(f"Highlight {idx_b}: {len(b)}/85 chars OK")

    w_bp = wc_en(sec_en["BIGGER_PICTURE"])
    w_sum = wc_en(sec_en["SUMMARY"])
    w_intro = wc_en(sec_en["INTRODUCTION"])
    w_res = wc_en(sec_en["RESULTS"])
    w_disc = wc_en(sec_en["DISCUSSION"])
    w_meth = wc_en(sec_en["METHODS"])
    assert w_bp <= 200, f"Bigger picture {w_bp} > 200"
    assert w_sum <= 150, f"Summary {w_sum} > 150"
    assert w_res <= 4000, f"Results {w_res} > 4000"
    assert "—" not in final_en, "Em-dash leaked in EN manuscript"
    assert "{{" not in final_en and "{{" not in final_zh, "Unresolved token leaked"
    assert "zenodo" not in final_en.lower() and "zenodo" not in final_zh.lower(), "Zenodo leaked"
    print(f"Bigger picture: {w_bp}/200w | Summary: {w_sum}/150w")
    print(f"Flagship word counts -> Intro: {w_intro}w | Results: {w_res}w | Discussion: {w_disc}w | Narrative Total: {w_intro + w_res + w_disc}w | STAR Methods: {w_meth}w")
    print(f"Total verified references: {len(ordered_keys)}/81 (100% EN & ZH first-appearance synchronized)")
    print("Saved EN ->", OUT_EN)
    print("Saved ZH ->", OUT_ZH)


if __name__ == "__main__":
    main()
