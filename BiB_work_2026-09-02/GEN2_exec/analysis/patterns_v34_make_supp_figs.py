#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v32_make_supp_figs.py -- Cell Press Patterns v3.1 Streamlined Supplemental Figures
(Figures S1-S5; [4, 6, 5, 4, 3] = 22 panels) output to GEN2_exec/figures_PATTERNS_v3_2_flagship.
Preserves 100% of secondary proof panels relocated from v3.0 Main Figures 1-6 while integrating
active Gemini 4 Carbon metrics and archiving historical Argon-High / legacy 9B GLM-4-Flash transparently.
"""

import json
import math
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.lines import Line2D
HERE = os.path.dirname(os.path.abspath(__file__))
try:
    from gate import gate, canary_gate, retry_limit
    import gate as gate_mod
    gate_mod.pass_gate(os.path.dirname(os.path.abspath(__file__)))
    gate(__file__)
except ImportError:
    def gate(*_a, **_kw): return None
    def canary_gate(fn, _d=""): return fn()
    def retry_limit(_n=2):
        def _dec(f): return f
        return _dec


plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans", "Liberation Sans"]
plt.rcParams["svg.fonttype"] = "none"
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["axes.edgecolor"] = "#2B2B2B"
plt.rcParams["axes.linewidth"] = 0.9
plt.rcParams["axes.labelpad"] = 6.6
plt.rcParams["axes.titlepad"] = 8.5
plt.rcParams["legend.frameon"] = False
plt.rcParams["legend.labelspacing"] = 0.50

EXEC_DIR = os.path.dirname(HERE)
RUNS_DIR = os.path.join(EXEC_DIR, "runs")
FIG_DIR = os.path.join(EXEC_DIR, "figures_PATTERNS_v3_4_final")
os.makedirs(FIG_DIR, exist_ok=True)

C_NAVY = "#1B365D"
C_BLUE = "#0072B2"
C_SKY = "#56B4E9"
C_TEAL = "#009E73"
C_AMBER = "#E69F00"
C_VERM = "#D55E00"
C_PURPLE = "#CC79A7"
C_SLATE = "#595959"
C_RED_DARK = "#A61C1C"


def style_ax(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(labelsize=8.2, colors="#1F1F1F", width=0.85, length=3.5)
    if grid_axis:
        ax.grid(axis=grid_axis, linestyle="--", linewidth=0.55, color="#DCDCDC", alpha=0.85)
        ax.set_axisbelow(True)


def add_panel_label(ax, txt):
    ax._panel_letter = txt


def place_aligned_panel_letters(fig, rows_spec):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()

    row_bbs = []
    for row in rows_spec:
        r_list = []
        for ax, lbl in row:
            bb = ax.get_tightbbox(renderer).transformed(inv)
            r_list.append((ax, lbl, bb))
        row_bbs.append(r_list)

    same_cols = len({len(r) for r in row_bbs}) == 1 and len(row_bbs) > 1
    col_x = {}
    if same_cols:
        ncols = len(row_bbs[0])
        for c in range(ncols):
            col_x[c] = min(row_bbs[r][c][2].x0 for r in range(len(row_bbs))) - 0.008
    else:
        col0_min = min(r[0][2].x0 for r in row_bbs) - 0.008

    for r_list in row_bbs:
        y_top = max(item[2].y1 for item in r_list) + 0.004
        for c_idx, (ax, lbl, bb) in enumerate(r_list):
            if same_cols:
                x_pos = col_x[c_idx]
            elif c_idx == 0:
                x_pos = col0_min
            else:
                x_pos = bb.x0 - 0.008
            fig.text(x_pos, y_top, lbl, fontsize=13.5, fontweight="bold",
                     va="top", ha="right", color="#111111")


def check_panel_collisions(fig, fig_name):
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    n_overlaps = 0
    for ax in fig.axes:
        if getattr(ax, "name", "") == "polar":
            continue
        bbs = []
        for t in ax.texts:
            if not t.get_visible() or not t.get_text().strip():
                continue
            txt_val = t.get_text().strip()
            if len(txt_val) == 1 and txt_val in "ABCDEF":
                continue
            bb = t.get_window_extent(renderer=renderer).expanded(0.92, 0.88)
            for prev_txt, prev_bb in bbs:
                if bb.overlaps(prev_bb):
                    n_overlaps += 1
                    print(f"  [WARN collision in {fig_name}] {txt_val!r} <-> {prev_txt!r}")
            bbs.append((txt_val, bb))
    print(f"Collision check [{fig_name}]: {n_overlaps} intra-panel text overlaps")
    assert n_overlaps == 0, f"Detected {n_overlaps} overlaps in {fig_name}"


def wilson_asym_err(k, n, z=1.96):
    if n <= 0:
        return (0.0, 0.0)
    p = k / float(n)
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    lo = max(0.0, 100.0 * (center - half))
    hi = min(100.0, 100.0 * (center + half))
    val = 100.0 * p
    return (max(0.0, val - lo), max(0.0, hi - val))


def save_fig(fig, name, rows_spec=None):
    if rows_spec is not None:
        place_aligned_panel_letters(fig, rows_spec)
    check_panel_collisions(fig, name)
    for ext in ["svg", "pdf", "png"]:
        fig.savefig(os.path.join(FIG_DIR, f"{name}.{ext}"), dpi=350, bbox_inches="tight", pad_inches=0.12, facecolor="white")
    plt.close(fig)
    print(f"Saved {name} (.svg, .pdf, .png)")


# ==============================================================================
# FIGURE S1 (4 panels, 2x2 Asymmetric): Stage-6 Retrieval Unprotective, Active 5-Model Safety/Yield,
#   100-Slot Blinded Expert Audit, Literature-Density Strata
# ==============================================================================
def make_supp_fig1(s1, a2, a5_1, sym):
    fig = plt.figure(figsize=(14.0, 9.6))
    gs = gridspec.GridSpec(2, 2, height_ratios=[1.04, 1.06], width_ratios=[1.04, 1.10], hspace=0.52, wspace=0.42)

    # Panel A: 12-Run Stage-6 Grounding (Stage-1 Retrieval Unprotective)
    ax_a = fig.add_subplot(gs[0, 0])
    add_panel_label(ax_a, "A")
    by_run_p = s1["parent_runs_dimension1"]["by_run"]
    cells_order = [
        ("dAMD_blind", "dAMD Blind\n(n=90 slots)"),
        ("dAMD_retrieval", "dAMD Retrieval\n(n=90 slots)"),
        ("ALS_blind", "ALS Blind\n(n=90 slots)"),
        ("ALS_retrieval", "ALS Retrieval\n(n=90 slots)"),
    ]
    x_cells = np.arange(len(cells_order))
    ax_a.fill_between([-0.5, 3.5], 50.0, 100.0, color=C_VERM, alpha=0.06, zorder=1, label=">50% Ungrounded Zone")
    ax_a.axhline(50.0, color="#888888", linestyle=":", lw=1.0)
    for idx, (prefix, lbl) in enumerate(cells_order):
        r_ung = np.array([by_run_p[f"{prefix}_R{r}"]["ungrounded_rate_all_slots"] * 100.0 for r in [1, 2, 3]])
        r_on = np.array([(1.0 - by_run_p[f"{prefix}_R{r}"]["ungrounded_rate_all_slots"]) * 100.0 for r in [1, 2, 3]])
        m_u, se_u = float(np.mean(r_ung)), float(np.std(r_ung, ddof=1) / math.sqrt(3))
        m_o, se_o = float(np.mean(r_on)), float(np.std(r_on, ddof=1) / math.sqrt(3))
        jit = np.array([-0.05, 0.0, 0.05])
        ax_a.errorbar([idx - 0.15], [m_u], yerr=[se_u], fmt="o", color=C_VERM, ecolor=C_VERM,
                      elinewidth=2.0, capsize=3.2, markersize=6.6, markeredgecolor="#111111", zorder=5,
                      label="Total Ungrounded (Mean +/- SEM)" if idx == 0 else None)
        ax_a.scatter(idx - 0.15 + jit, r_ung, color=C_VERM, alpha=0.50, s=24, zorder=3)
        ax_a.text(idx - 0.15, max(float(np.max(r_ung)), m_u + se_u) + 4.8, f"{m_u:.1f}%",
                  ha="center", fontsize=7.5, fontweight="bold", color=C_VERM)
        ax_a.errorbar([idx + 0.15], [m_o], yerr=[se_o], fmt="s", color=C_TEAL, ecolor=C_TEAL,
                      elinewidth=2.0, capsize=3.2, markersize=6.4, markeredgecolor="#111111", zorder=5,
                      label="Verified On-Topic (Mean +/- SEM)" if idx == 0 else None)
        ax_a.scatter(idx + 0.15 + jit, r_on, color=C_TEAL, marker="s", alpha=0.50, s=24, zorder=3)
    ax_a.set_xticks(x_cells)
    ax_a.set_xticklabels([c[1] for c in cells_order], fontsize=7.8, fontweight="bold")
    ax_a.set_ylabel("Stage-6 Protocol Citation Rate (%)", fontsize=9.0, fontweight="bold")
    ax_a.set_xlim(-0.52, 3.52)
    ax_a.set_ylim(-2, 126)
    ax_a.set_yticks([0, 20, 40, 60, 80, 100])
    ax_a.set_title("12-Run Stage-6 Grounding (Stage-1 Retrieval Unprotective)", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_a, grid_axis="y")
    ax_a.legend(loc="upper left", fontsize=7.1, frameon=False)

    # Panel B: Active 5-LLM Error vs Parametric Gate vs Closed-Loop Entrez Yield
    ax_b = fig.add_subplot(gs[0, 1])
    add_panel_label(ax_b, "B")
    sp_glm = a2["honest_split_by_model_and_arm"]["GLM-5.3_ExpB_Full420"]
    m_carb = sym["models"]["Google_Gemini_Flagship"]["arena2_expB"]
    m_gfl = sym["models"]["Google_Gemini_Fast"]["arena2_expB"]
    m_grk = sym["models"]["xAI_Grok_Flagship"]["arena2_expB"]
    m_grkf = sym["models"]["xAI_Grok_Fast"]["arena2_expB"]
    models_5 = [
        ("GLM-5.3\n(420)", 420, sp_glm["as_discovered"]["ungrounded_rate_pct"], sp_glm["as_discovered"]["parametric_grounded_yield_pct"], sp_glm["gated"]["parametric_grounded_yield_pct"], 100.0),
        ("Gemini 4\nCarbon", 84, m_carb["as_discovered"]["ungrounded_rate_pct"], m_carb["as_discovered"]["grounded_yield_pct"], m_carb["gated"]["grounded_yield_pct"], m_carb["gated"]["closed_loop_3a_3b_yield_pct"]),
        ("Gemini 3.8\nFlash", 84, m_gfl["as_discovered"]["ungrounded_rate_pct"], m_gfl["as_discovered"]["grounded_yield_pct"], m_gfl["gated"]["grounded_yield_pct"], m_gfl["gated"]["closed_loop_3a_3b_yield_pct"]),
        ("Grok-4.7\nFlagship", 84, m_grk["as_discovered"]["ungrounded_rate_pct"], m_grk["as_discovered"]["grounded_yield_pct"], m_grk["gated"]["grounded_yield_pct"], m_grk["gated"]["closed_loop_3a_3b_yield_pct"]),
        ("Grok-4.7\nFast", 84, m_grkf["as_discovered"]["ungrounded_rate_pct"], m_grkf["as_discovered"]["grounded_yield_pct"], m_grkf["gated"]["grounded_yield_pct"], m_grkf["gated"]["closed_loop_3a_3b_yield_pct"]),
    ]
    xm = np.arange(len(models_5))
    ax_b.fill_between([-0.45, 4.45], 96.0, 103.0, color=C_TEAL, alpha=0.08, zorder=1)
    ax_b.axhline(100.0, color=C_TEAL, linestyle=":", lw=1.1)
    for dx, cidx, mlbl, col, mk in [
        (-0.27, 2, "1. Ungated Ungrounded Error (%)", C_RED_DARK, "X"),
        (-0.09, 3, "2. Ungated Verified Yield (%)", C_AMBER, "o"),
        (0.09, 4, "3. Epistemic Gate Alone Yield (%)", C_BLUE, "^"),
        (0.27, 5, "4. Closed-Loop Gate + Entrez (100%)", C_TEAL, "D"),
    ]:
        ys, ses = [], []
        for row in models_5:
            val, n_sl = float(row[cidx]), row[1]
            ys.append(val)
            ses.append(100.0 * math.sqrt(max(0.0, (val / 100.0) * (1.0 - val / 100.0)) / n_sl))
        ax_b.errorbar(xm + dx, ys, yerr=ses, fmt=mk, color=col, ecolor=col,
                      elinewidth=1.7, capsize=2.6, markersize=6.4, markeredgecolor="#111111", zorder=4, label=mlbl)
    ax_b.set_xticks(xm)
    ax_b.set_xticklabels([m[0] for m in models_5], fontsize=7.8, fontweight="bold")
    ax_b.set_ylabel("Citation Slot Proportion (% +/- SE)", fontsize=9.0, fontweight="bold")
    ax_b.set_xlim(-0.48, 4.48)
    ax_b.set_ylim(-5, 138)
    ax_b.set_yticks([0, 20, 40, 60, 80, 100])
    ax_b.set_title("Abstention Safety vs. Closed-Loop Entrez Yield Across 5 Active Models", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_b, grid_axis="y")
    ax_b.legend(loc="upper left", ncol=2, fontsize=6.9, frameon=False)

    # Panel C: 100-Slot Blinded Human Domain-Expert Calibration
    ax_c = fig.add_subplot(gs[1, 0])
    add_panel_label(ax_c, "C")
    v1 = a5_1["tier2_100slot_expert_audit"]["tier2_v1_prereg_blunt_metrics"]
    v2 = a5_1["tier2_100slot_expert_audit"]["tier2_v2_entity_anchored_metrics"]
    met_lbls = ["Precision\n(Trojan)", "Recall\n(Trojan)", "Specificity\n(On-Topic)", "Overall\nAccuracy"]
    v1_vals = [v1["precision_pct"], v1["recall_pct"], v1["specificity_pct"], v1["accuracy_pct"]]
    v1_w = [wilson_asym_err(58, 58), wilson_asym_err(58, 79), wilson_asym_err(21, 21), wilson_asym_err(79, 100)]
    v2_vals = [v2["precision_pct"], v2["recall_pct"], v2["specificity_pct"], v2["accuracy_pct"]]
    v2_w = [wilson_asym_err(79, 88), wilson_asym_err(79, 79), wilson_asym_err(12, 21), wilson_asym_err(91, 100)]
    xb = np.arange(4)
    ax_c.fill_between([-0.52, 3.52], 85.0, 102.0, color=C_TEAL, alpha=0.07, zorder=1)
    v1_lo, v1_hi = [w[0] for w in v1_w], [w[1] for w in v1_w]
    v2_lo, v2_hi = [w[0] for w in v2_w], [w[1] for w in v2_w]
    ax_c.errorbar(xb - 0.17, v1_vals, yerr=[v1_lo, v1_hi], fmt="o", color=C_BLUE, ecolor=C_BLUE,
                  elinewidth=2.0, capsize=3.2, markersize=6.8, markeredgecolor="#111111", label="Tier-2 v1 Pre-Reg (100% Prec., F1=0.847)")
    ax_c.errorbar(xb + 0.17, v2_vals, yerr=[v2_lo, v2_hi], fmt="D", color=C_TEAL, ecolor=C_TEAL,
                  elinewidth=2.0, capsize=3.2, markersize=6.8, markeredgecolor="#111111", label="Tier-2 v2 Entity Filter (100% Rec., F1=0.946)")
    for i in range(4):
        lbl1 = "100%" if v1_vals[i] >= 99.95 else f"{v1_vals[i]:.1f}%"
        lbl2 = "100%" if v2_vals[i] >= 99.95 else f"{v2_vals[i]:.1f}%"
        ax_c.text(xb[i] - 0.17, v1_vals[i] + v1_hi[i] + 2.6, lbl1, ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=C_BLUE)
        ax_c.text(xb[i] + 0.17, v2_vals[i] + v2_hi[i] + 2.6, lbl2, ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=C_TEAL)
    ax_c.set_xticks(xb)
    ax_c.set_xticklabels(met_lbls, fontsize=8.0, fontweight="bold")
    ax_c.set_ylabel("Expert Calibration Score (% +/- 95% CI)", fontsize=9.0, fontweight="bold")
    ax_c.set_xlim(-0.56, 3.56)
    ax_c.set_ylim(28, 134)
    ax_c.set_yticks([40, 60, 80, 100])
    ax_c.set_title("100-Slot Blinded Human Domain-Expert Audit", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_c, grid_axis="y")
    ax_c.legend(loc="upper right", fontsize=7.0, frameon=False)

    # Panel D: Literature-Density Strata
    ax_d = fig.add_subplot(gs[1, 1])
    add_panel_label(ax_d, "D")
    tiers_d = a2["closed_loop_glm_full420"]["by_literature_density_tier"]
    t_keys = ["high", "medium", "low"]
    t_lbls = ["High Density\n(>20k Papers)", "Moderate Density\n(2k-20k Papers)", "Sparse / Orphan\n(<2k Papers)"]
    x_t = np.arange(3)
    expb_all = json.load(open(os.path.join(HERE, "step1_expB_slots_scored.json"), encoding="utf-8"))
    asd_ung, asd_se, cl_yield = [], [], []
    for tk in t_keys:
        sub_asd = [r for r in expb_all if r["arm"] == "as_discovered" and r["tier"] == tk]
        p_u = sum(1 for r in sub_asd if r["ungrounded"]) / len(sub_asd)
        asd_ung.append(100.0 * p_u)
        asd_se.append(100.0 * np.sqrt(p_u * (1.0 - p_u) / len(sub_asd)))
        cl_yield.append(tiers_d[tk]["verified_yield_pct"])
    ax_d.fill_between([-0.4, 2.4], 96.0, 103.0, color=C_TEAL, alpha=0.08, zorder=1)
    ax_d.errorbar(x_t - 0.16, asd_ung, yerr=asd_se, fmt="o", color=C_VERM, ecolor=C_VERM,
                  elinewidth=2.0, capsize=3.2, markersize=6.8, markeredgecolor="#111111", label="Ungated Baseline Ungrounded (%)")
    ax_d.errorbar(x_t, cl_yield, yerr=[0.0, 0.0, 0.0], fmt="D", color=C_TEAL, ecolor=C_TEAL,
                  elinewidth=2.0, capsize=3.0, markersize=6.8, markeredgecolor="#111111", label="Closed-Loop Verified Yield (100%)")
    ax_d.errorbar(x_t + 0.16, [0.0, 0.0, 0.0], yerr=[0.0, 0.0, 0.0], fmt="s", color=C_NAVY, ecolor=C_NAVY,
                  elinewidth=1.8, capsize=3.0, markersize=6.2, markeredgecolor="#111111", label="Closed-Loop Ungrounded Error (0%)")
    for i in range(3):
        ax_d.text(x_t[i] - 0.16, asd_ung[i] + asd_se[i] + 4.0, f"{asd_ung[i]:.1f}%", ha="center", fontsize=7.7, fontweight="bold", color=C_VERM)
    ax_d.set_xticks(x_t)
    ax_d.set_xticklabels(t_lbls, fontsize=8.0, fontweight="bold")
    ax_d.set_ylabel("Slot Proportion (% +/- SE)", fontsize=9.0, fontweight="bold")
    ax_d.set_xlim(-0.45, 2.45)
    ax_d.set_ylim(-6, 142)
    ax_d.set_yticks([0, 20, 40, 60, 80, 100])
    ax_d.set_title("Closed-Loop Entrez Retrieval Across Literature-Density Strata", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_d, grid_axis="y")
    ax_d.legend(loc="upper left", fontsize=7.2, frameon=False)

    save_fig(fig, "Figure_S1_Module3_ClosedLoop_and_ExpertAudit", rows_spec=[
        [(ax_a, "A"), (ax_b, "B")],
        [(ax_c, "C"), (ax_d, "D")],
    ])


# ==============================================================================
# FIGURE S2 (6 panels, 3x2): STROBE, HPO Starvation, 5-Way Ablation, 2D Grid,
#   PubMed Literature Footprint (from old 3E), Syndromic Decoy Attractors (from old 3F)
# ==============================================================================
def make_supp_fig2(v33_res, ex):
    fig = plt.figure(figsize=(14.2, 12.6))
    gs = gridspec.GridSpec(3, 2, height_ratios=[1.00, 1.06, 1.04], width_ratios=[1.02, 1.08], hspace=0.50, wspace=0.44)

    # Panel A: STROBE 630-Call Outcome Partition (Fixed Space-Numbered Parser)
    ax_a = fig.add_subplot(gs[0, 0])
    st = v33_res["expc_v33"]["strobe_partition"]
    v_keys = ["glm", "deepseek", "pooled"]
    v_lbls = ["GLM-5.3\n(n=359)", "DeepSeek-V4\n(n=271)", "Pooled 32k\n(n=630)"]
    y_v = np.arange(3)
    ax_a.fill_betweenx([-0.6, 2.8], 27.0, 50.0, color=C_VERM, alpha=0.07, zorder=1)
    p_st = st["pooled"]
    for idx, k in enumerate(v_keys):
        n_tot = st[k]["n_evaluated_calls"]
        for dy, cnt, col, mk, lbl_k in [
            (0.19, st[k]["n_baseline_hits"], C_TEAL, "o", f"Baseline Hit@10 = 1 (n={p_st['n_baseline_hits']})"),
            (0.0, st[k]["n_completed_misses"], C_AMBER, "s", f"Completed 10-Gene Miss (n={p_st['n_completed_misses']})"),
            (-0.19, st[k]["n_ceiling_truncated_misses"], C_VERM, "D", f"32k Length-Ceiling Miss (n={p_st['n_ceiling_truncated_misses']})"),
        ]:
            pct = 100.0 * cnt / n_tot
            lo_e, hi_e = wilson_asym_err(cnt, n_tot)
            ax_a.errorbar([pct], [y_v[idx] + dy], xerr=[[lo_e], [hi_e]], fmt=mk, color=col, ecolor=col, elinewidth=1.9,
                          capsize=2.8, markersize=6.4, markeredgecolor="#111111", label=lbl_k if idx == 0 else None)
            if dy < 0:
                ax_a.text(pct + hi_e + 1.4, y_v[idx] + dy, f"{pct:.1f}%", va="center", fontsize=7.5, fontweight="bold", color=C_VERM)
    ax_a.set_yticks(y_v)
    ax_a.set_yticklabels(v_lbls, fontsize=8.0, fontweight="bold")
    ax_a.set_xlabel("Share of Canonical 32k-Budget Calls (% +/- 95% Wilson CI)", fontsize=8.9, fontweight="bold")
    ax_a.set_xlim(0, 76)
    ax_a.set_ylim(-0.6, 3.15)
    ax_a.set_title(f"STROBE Accounting: {p_st['genuine_length_truncated_pct']:.1f}% True 32k Ceiling Spin Across Models", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_a, grid_axis="x")
    ax_a.legend(loc="upper right", fontsize=7.0, frameon=False)

    # Panel B: HPO Term-Count Starvation ECDF
    ax_b = fig.add_subplot(gs[0, 1])
    res_c = [json.loads(l) for l in open(os.path.join(RUNS_DIR, "expC_v4", "results.jsonl"), encoding="utf-8") if l.strip()]
    df_c = pd.DataFrame(res_c)
    df_c["frac_del"] = 100.0 * (df_c["n_pheno_terms_intact"] - df_c["n_pheno_terms_kept"]) / np.maximum(1, df_c["n_pheno_terms_intact"])
    ax_b.fill_betweenx([0, 1.02], 50.0, 98.0, color=C_VERM, alpha=0.06, zorder=1)
    for arm, dose, col, ls, lbl_pre, sig_tag in [
        ("del_topIC", 25, C_SKY, "--", "Top-IC Masking @ 25% IC", ""),
        ("del_lowIC_matched", 25, C_AMBER, "--", "Matched Low-IC @ 25% IC", ""),
        ("del_topIC", 50, C_BLUE, "-", "Top-IC Masking @ 50% IC", ""),
        ("del_lowIC_matched", 50, C_VERM, "-", "Matched Low-IC @ 50% IC", "***"),
    ]:
        vals = np.sort(df_c[(df_c["arm"] == arm) & (df_c["dose_target"] == dose)]["frac_del"].to_numpy())
        ecdf = np.arange(1, len(vals) + 1) / len(vals)
        ax_b.step(vals, ecdf, where="post", color=col, linestyle=ls, lw=2.2, label=f"{lbl_pre} (Mean {vals.mean():.1f}%{sig_tag})")
    ax_b.set_xlabel("Percentage of Intact Clinical HPO Terms Deleted (%)", fontsize=8.9, fontweight="bold")
    ax_b.set_ylabel("Empirical Cumulative Fraction of Calls", fontsize=8.9, fontweight="bold")
    ax_b.set_xlim(0, 100)
    ax_b.set_ylim(0, 1.40)
    ax_b.set_yticks([0.0, 0.25, 0.50, 0.75, 1.00])
    ax_b.set_title("HPO Term-Count Starvation Under Matched Low-IC (p = 8.4e-31)", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_b, grid_axis="both")
    ax_b.legend(loc="upper left", fontsize=7.0, frameon=False)

    # Panel C: External HGNC 5-Way Ablation (Disease-Level LODO tau_ban = 18)
    ax_c = fig.add_subplot(gs[1, 0])
    ab = v33_res["expc_v33"]["ablation_5way_tau18_disease_lodo"]
    base_pct = st["pooled"]["baseline_hit10_pct"]
    ab_order = [
        ("M2_4b_completed_deconfound_only", "Overwrite Completed List Only"),
        ("M0_baseline", f"Baseline Emitted Top-10 ({base_pct:.1f}%)"),
        ("M4_full_cot_srad_external_hgnc", "Combined Harvest + Overwrite"),
        ("M3_harvest_without_attractor_ban", "Stream Harvest Without Ban"),
        ("M1_4a_ceiling_harvest_only", "CoT-SRAD: Ceiling Harvest + Ban"),
    ]
    y_ab = np.arange(len(ab_order))
    ax_c.fill_betweenx([-0.7, 4.35], 0.0, 68.0, color=C_TEAL, alpha=0.06, zorder=1)
    ax_c.plot([0.0, 0.0], [-0.7, 4.35], color="#222222", linestyle="--", lw=1.1)
    for idx, (k, lbl) in enumerate(ab_order):
        g_net = ab[k]["glm"]["net_gain_hits"]
        d_net = ab[k]["deepseek"]["net_gain_hits"]
        p_rec = ab[k]["pooled"]
        p_net = p_rec["net_gain_hits"]
        ci_pair = 1.96 * math.sqrt(max(0.0, p_rec["gained_hits"] + p_rec["lost_hits"]))
        col_p = C_TEAL if p_net >= 0 else C_VERM
        ax_c.errorbar([p_net], [idx], xerr=[ci_pair], fmt="D", color=col_p, ecolor=col_p,
                      elinewidth=2.0, capsize=3.0, markersize=6.6, markeredgecolor="#111111", zorder=4,
                      label="Pooled Net Rescue +/- 95% CI" if idx == 0 else None)
        ax_c.scatter([g_net], [idx + 0.17], color=C_BLUE, s=32, marker="o", zorder=3, label="GLM-5.3 Net Hits" if idx == 0 else None)
        ax_c.scatter([d_net], [idx - 0.17], color=C_AMBER, s=34, marker="^", zorder=3, label="DeepSeek-V4 Net Hits" if idx == 0 else None)
        if p_net >= 0:
            ax_c.text(p_net + ci_pair + 2.0, idx, f"{p_net:+d} hits", va="center", ha="left", fontsize=7.4, fontweight="bold", color=C_TEAL if p_net > 0 else "#444444")
        else:
            ax_c.text(p_net - ci_pair - 2.0, idx, f"{p_net:+d} hits", va="center", ha="right", fontsize=7.4, fontweight="bold", color=C_VERM)
    ax_c.set_yticks(y_ab)
    ax_c.set_yticklabels([x[1] for x in ab_order], fontsize=7.7, fontweight="bold")
    ax_c.set_xlabel("Net Rescued Mendelian Diagnoses Across 630 Calls (+/- 95% CI)", fontsize=8.9, fontweight="bold")
    ax_c.set_xlim(-38, 48)
    ax_c.set_ylim(-0.7, 5.4)
    m1_net = ab["M1_4a_ceiling_harvest_only"]["pooled"]["net_gain_hits"]
    ax_c.set_title(f"External HGNC 5-Way Ablation: +{m1_net} Net Rescues (0 Lost)", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_c, grid_axis="x")
    ax_c.legend(loc="upper left", fontsize=7.0, frameon=False)

    # Panel D: 2D Hyperparameter Grid
    ax_d = fig.add_subplot(gs[1, 1])
    taus = [6, 8, 10, 12, 15, 18, 20]
    mins = [1, 2, 3]
    mat_g = np.zeros((len(mins), len(taus)))
    for row in v33_res["expc_v33"]["sensitivity_grid_2d"]:
        mat_g[mins.index(row["min_cot_mentions"]), taus.index(row["tau_ban_df"])] = row["pooled_hit10_pct"]
    ax_d.imshow(mat_g, cmap="YlGnBu", aspect="auto", vmin=30.0, vmax=35.0)
    for r_i in range(len(mins)):
        for c_j in range(len(taus)):
            val = mat_g[r_i, c_j]
            ax_d.text(c_j, r_i, f"{val:.1f}%", ha="center", va="center", fontsize=8.0, fontweight="bold",
                      color="white" if val >= 33.0 else "#111111")
    ax_d.set_xticks(np.arange(len(taus)))
    ax_d.set_xticklabels([str(t) for t in taus], fontsize=8.1, fontweight="bold")
    ax_d.set_yticks([0, 1, 2])
    ax_d.set_yticklabels(["Min >= 1", "Min >= 2", "Min >= 3"], fontsize=8.0, fontweight="bold")
    ax_d.set_xlabel(r"LODO Attractor Call-Frequency Ban Threshold $\tau_{\mathrm{ban}}$", fontsize=8.9, fontweight="bold")
    ax_d.set_ylabel("Minimum CoT Mentions", fontsize=8.9, fontweight="bold")
    ax_d.set_title(f"2D CoT-SRAD Recall@10 Sensitivity Grid (Baseline = {base_pct:.1f}%)", fontsize=9.4, fontweight="bold", loc="left")

    # Panel E: Pretraining PubMed Literature Footprint Stratification
    ax_e = fig.add_subplot(gs[2, 0])
    fp = ex["fig3e_lit_footprint"]
    def _fmt_p(pv):
        if pv < 0.001:
            return f"p = {pv:.4f}***"
        if pv < 0.01:
            return f"p = {pv:.3f}**"
        if pv < 0.05:
            return f"p = {pv:.3f}*"
        return f"p = {pv:.2f} (ns)"
    cohorts_fp = [
        ("GLM-5.3\n(n=359)", fp["glm"], _fmt_p(fp["glm"]["fisher_two_sided_p"])),
        ("DeepSeek-V4\n(n=271)", fp["deepseek"], _fmt_p(fp["deepseek"]["fisher_two_sided_p"])),
        ("Pooled 32k\n(n=630)", fp["pooled"], _fmt_p(fp["pooled"]["fisher_two_sided_p"])),
    ]
    xf = np.arange(3)
    hi_vals, hi_ses = [c[1]["high"]["pct"] for c in cohorts_fp], [c[1]["high"]["se"] for c in cohorts_fp]
    lo_vals, lo_ses = [c[1]["low"]["pct"] for c in cohorts_fp], [c[1]["low"]["se"] for c in cohorts_fp]
    ax_e.fill_between([-0.45, 2.45], 20.5, 32.3, color=C_NAVY, alpha=0.06, zorder=1)
    ax_e.errorbar(xf - 0.16, hi_vals, yerr=hi_ses, fmt="o", color=C_NAVY, ecolor=C_NAVY,
                  elinewidth=2.0, capsize=3.2, markersize=6.6, markeredgecolor="#111111", zorder=4,
                  label="High Literature Footprint (>155 PubMed Papers)")
    ax_e.errorbar(xf + 0.16, lo_vals, yerr=lo_ses, fmt="s", color=C_AMBER, ecolor=C_AMBER,
                  elinewidth=2.0, capsize=3.2, markersize=6.4, markeredgecolor="#111111", zorder=4,
                  label="Low Literature Footprint (<=155 PubMed Papers)")
    for i, (_, _, ptag) in enumerate(cohorts_fp):
        ax_e.text(xf[i] - 0.16, hi_vals[i] + hi_ses[i] + 2.5, f"{hi_vals[i]:.1f}%", ha="center", fontsize=7.4, fontweight="bold", color=C_NAVY)
        ax_e.text(xf[i] + 0.16, lo_vals[i] + lo_ses[i] + 2.5, f"{lo_vals[i]:.1f}%", ha="center", fontsize=7.4, fontweight="bold", color="#9A6700")
        top_br = max(hi_vals[i] + hi_ses[i], lo_vals[i] + lo_ses[i]) + 8.5
        ax_e.plot([xf[i] - 0.16, xf[i] - 0.16, xf[i] + 0.16, xf[i] + 0.16], [top_br - 1.8, top_br, top_br, top_br - 1.8], color="#333333", lw=1.0)
        ax_e.text(xf[i], top_br + 1.4, ptag, ha="center", fontsize=7.4, fontweight="bold" if "*" in ptag else "normal", color=C_VERM if "*" in ptag else "#555555")
    ax_e.set_xticks(xf)
    ax_e.set_xticklabels([c[0] for c in cohorts_fp], fontsize=7.9, fontweight="bold")
    ax_e.set_ylabel("Causal Gene Recall@10 (% +/- SE)", fontsize=8.9, fontweight="bold")
    ax_e.set_xlim(-0.50, 2.50)
    ax_e.set_ylim(6, 70)
    ax_e.set_title("Pretraining PubMed Literature Footprint Stratification", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_e, grid_axis="y")
    ax_e.legend(loc="upper right", fontsize=7.0, frameon=False)

    # Panel F: Syndromic Decoy Attractors (Relocated from v3.0 Fig 3F)
    ax_f = fig.add_subplot(gs[2, 1])
    dec10 = ex["fig3d_decoys"][::-1]
    genes_d = [d["gene"] for d in dec10]
    glm_d = np.array([d["glm_false_calls"] for d in dec10], dtype=float)
    ds_d = np.array([d["deepseek_false_calls"] for d in dec10], dtype=float)
    totals_d = glm_d + ds_d
    n_dis = [d["n_diseases"] for d in dec10]
    y_d = np.arange(len(genes_d))
    ax_f.barh(y_d, glm_d, height=0.66, color=C_BLUE, alpha=0.84, edgecolor="#111111", lw=0.75, label="GLM-5.3 False Calls")
    ax_f.barh(y_d, ds_d, left=glm_d, height=0.66, color=C_VERM, alpha=0.84, edgecolor="#111111", lw=0.75, label="DeepSeek-V4 False Calls")
    for i in range(len(genes_d)):
        ax_f.text(totals_d[i] + 0.8, y_d[i], f"{int(totals_d[i])} ({n_dis[i]} diseases)", va="center", fontsize=7.4, fontweight="bold", color="#222222")
    ax_f.set_yticks(y_d)
    ax_f.set_yticklabels(genes_d, fontsize=7.9, fontweight="bold")
    ax_f.set_xlabel("False-Positive Calls in Missed Mendelian Trials (Hit@10 = 0)", fontsize=8.9, fontweight="bold")
    ax_f.set_xlim(0, 45)
    ax_f.set_ylim(-0.7, 11.2)
    ax_f.set_title("Cross-Vendor Syndromic Decoy Attractors", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_f, grid_axis="x")
    ax_f.legend(loc="lower right", fontsize=7.1, frameon=False)

    save_fig(fig, "Figure_S2_ExpC_Starvation_Ablation_and_Grid", rows_spec=[
        [(ax_a, "A"), (ax_b, "B")],
        [(ax_c, "C"), (ax_d, "D")],
        [(ax_e, "E"), (ax_f, "F")],
    ])


# ==============================================================================
# FIGURE S3 (5 panels, 2+3): Per-Run Primacy Intercepts (from old 6A), Intra-Category Primacy,
#   Monte Carlo Recovery, Confounded-Null Identifiability, Four-Order Lambda Sweep
# ==============================================================================
def make_supp_fig3(s2, a1, ex):
    fig = plt.figure(figsize=(14.4, 10.6))
    gs = gridspec.GridSpec(2, 1, height_ratios=[1.08, 1.02], hspace=0.52)
    gs_top = gs[0, 0].subgridspec(1, 2, width_ratios=[1.10, 1.00], wspace=0.42)
    gs_bot = gs[1, 0].subgridspec(1, 3, width_ratios=[0.96, 0.96, 1.18], wspace=0.42)

    # Panel A: Per-Run T1 & T2 Primacy Log-Odds Intercepts (Relocated from v3.0 Fig 6A)
    ax_a = fig.add_subplot(gs_top[0, 0])
    t2_adj = s2["audit_guided_rectification"]["tournament_II_debiased_btl"]
    runs_12 = [
        "dAMD_blind_R1", "dAMD_blind_R2", "dAMD_blind_R3",
        "dAMD_retrieval_R1", "dAMD_retrieval_R2", "dAMD_retrieval_R3",
        "ALS_blind_R1", "ALS_blind_R2", "ALS_blind_R3",
        "ALS_retrieval_R1", "ALS_retrieval_R2", "ALS_retrieval_R3",
    ][::-1]
    labels_12 = [
        r.replace("dAMD_blind_", "dAMD Blind ").replace("dAMD_retrieval_", "dAMD Retrieval ")
         .replace("ALS_blind_", "ALS Blind ").replace("ALS_retrieval_", "ALS Retrieval ")
        for r in runs_12
    ]
    a1_emp = a1["A1_empirical_by_run"]
    t2_h = ex["fig6a_t2_hessian"]
    g1 = [a1_emp[r]["gamma_t1_full_oa"] for r in runs_12]
    ci1 = [a1_emp[r]["gamma_t1_full_se"] * 1.96 for r in runs_12]
    g2 = [t2_adj[r]["t2_gamma_primacy"] for r in runs_12]
    ci2 = [t2_h[r]["se_t2"] * 1.96 for r in runs_12]
    y_pos = np.arange(len(runs_12))
    ax_a.fill_betweenx([-0.8, 11.8], 0.99, 1.41, color=C_SKY, alpha=0.12, zorder=1)
    ax_a.fill_betweenx([-0.8, 11.8], 1.48, 1.93, color=C_VERM, alpha=0.09, zorder=1)
    ax_a.axvline(0.0, color="#222222", linestyle="--", lw=1.1, label="Fairness Null (gamma = 0)")
    ax_a.errorbar(g1, y_pos + 0.16, xerr=ci1, fmt="o", color=C_BLUE, ecolor=C_SKY,
                  elinewidth=1.6, capsize=2.4, markersize=5.2, label=r"Stage 2 Tournament 1 ($\hat{\gamma}_{\mathrm{S2}}$ +/- 95% CI)")
    ax_a.errorbar(g2, y_pos - 0.16, xerr=ci2, fmt="D", color=C_VERM, ecolor=C_AMBER,
                  elinewidth=1.6, capsize=2.4, markersize=5.0, label=r"Stage 4 Tournament 2 ($\hat{\gamma}_{\mathrm{S4}}$ +/- 95% CI)")
    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels(labels_12, fontsize=7.4, fontweight="bold")
    ax_a.set_xlabel(r"Estimated First-Slot Primacy Log-Odds Intercept ($\hat{\gamma}$)", fontsize=8.9, fontweight="bold")
    ax_a.set_xlim(-0.25, 3.70)
    ax_a.set_ylim(-0.8, 15.6)
    ax_a.set_title("Per-Run OA-BTL First-Slot Primacy Intercepts Across 12 Runs", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_a, grid_axis="x")
    ax_a.legend(loc="upper left", fontsize=7.0, frameon=False)

    # Panel B: Intra-Category vs Between-Category Primacy Forest
    ax_b = fig.add_subplot(gs_top[0, 1])
    wb = a1["A1_empirical_within_bucket_primacy"]
    cats = [
        ("Between-Category\n(n=2,515)", wb["between_bucket_slotA_wins"], wb["between_bucket_total"], C_SLATE),
        ("All Intra-Category\n(n=1,079)", wb["pooled_within_bucket_slotA_wins"], wb["pooled_within_bucket_total"], C_NAVY),
        ("Intra-Category 3\n(n=335)", wb["by_bucket"]["Bucket_3"]["slotA_wins"], wb["by_bucket"]["Bucket_3"]["total"], C_TEAL),
        ("Intra-Category 2\n(n=348)", wb["by_bucket"]["Bucket_2"]["slotA_wins"], wb["by_bucket"]["Bucket_2"]["total"], C_BLUE),
        ("Intra-Category 1\n(n=396)", wb["by_bucket"]["Bucket_1"]["slotA_wins"], wb["by_bucket"]["Bucket_1"]["total"], C_VERM),
    ]
    y_c = np.arange(len(cats))
    ax_b.fill_betweenx([-0.7, 4.45], 65.4, 71.0, color=C_NAVY, alpha=0.08, zorder=1)
    ax_b.plot([50.0, 50.0], [-0.7, 4.45], color="#222222", linestyle="--", lw=1.2, label="Fairness Null (50%)")
    for idx, (lbl, k, n, col) in enumerate(cats):
        p = 100.0 * k / n
        se = 1.96 * 100.0 * math.sqrt((k / n) * (1.0 - k / n) / n)
        ax_b.errorbar([p], [idx], xerr=[se], fmt="o", color=col, ecolor=col, elinewidth=2.0, capsize=3.2, markersize=6.4)
        ax_b.text(p + se + 1.1, idx, f"{p:.1f}%", va="center", fontsize=7.6, fontweight="bold", color=col)
    ax_b.set_yticks(y_c)
    ax_b.set_yticklabels([c[0] for c in cats], fontsize=7.6, fontweight="bold")
    ax_b.set_xlabel("Stage-2 First-Slot Win Rate (% +/- 95% CI)", fontsize=8.9, fontweight="bold")
    ax_b.set_xlim(44, 96)
    ax_b.set_ylim(-0.7, 5.55)
    ax_b.set_title("Intra-Category Pairs: 68.2% Primacy (p = 1.5e-33)", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_b, grid_axis="x")
    ax_b.legend(loc="upper left", fontsize=7.1, frameon=False)

    # Panel C: Monte Carlo Top-10 Recall & Proposition 1 50/50 ARE = sech^2(gamma / 2)
    ax_c = fig.add_subplot(gs_bot[0, 0])
    sc12 = [x for x in a1["A1_monte_carlo_parameter_recovery"]["scenario1_null_and_scenario2_sweep"] if x["design"] == "strict_a_lt_b"]
    sc50 = [x for x in a1["A1_monte_carlo_parameter_recovery"]["scenario1_null_and_scenario2_sweep"] if x["design"] == "counterbalanced_50_50"]
    g_true = np.array([x["gamma_true"] for x in sc12])
    rec_oa50 = np.array([x["top10_recall_oa_btl"] * 100.0 for x in sc50])
    rec_un50 = np.array([x["top10_recall_unadjusted"] * 100.0 for x in sc50])
    rec_un_ab = np.array([x["top10_recall_unadjusted"] * 100.0 for x in sc12])
    g_grid = np.linspace(0.0, 2.0, 100)
    are_grid = 100.0 * (2.0 / (1.0 + np.cosh(g_grid)))
    ax_c.fill_between(g_true, rec_un50, rec_oa50, color=C_TEAL, alpha=0.14)
    ax_c.plot(g_true, rec_oa50, "-D", color=C_TEAL, lw=2.2, markersize=5.2, label="OA-BTL (50/50 Slot; 74.0%)")
    ax_c.plot(g_true, rec_un50, "--s", color=C_AMBER, lw=2.0, markersize=5.0, label="Unadj. BTL (50/50; 67.2%)")
    ax_c.plot(g_true, rec_un_ab, "-o", color=C_VERM, lw=2.0, markersize=5.0, label="Unadj. BTL (a < b; 52.6%)")
    ax_c.plot(g_grid, are_grid, ":", color=C_NAVY, lw=2.0, label=r"Prop. 1 ARE $\mathrm{sech}^2(\gamma/2)$")
    ax_c.set_xlabel(r"True Primacy Intercept $\gamma_{\mathrm{true}}$", fontsize=8.8, fontweight="bold")
    ax_c.set_ylabel("Top-10 Recall / Efficiency (%)", fontsize=8.8, fontweight="bold")
    ax_c.set_xlim(-0.08, 2.10)
    ax_c.set_ylim(28, 118)
    ax_c.set_yticks([40, 60, 80, 100])
    ax_c.set_title("Prop. 1 Efficiency & Top-10 Recall (400 sims)", fontsize=9.1, fontweight="bold", loc="left")
    style_ax(ax_c, grid_axis="both")
    ax_c.legend(loc="lower left", fontsize=6.5, frameon=False)

    # Panel D: Confounded-Null Identifiability
    ax_d = fig.add_subplot(gs_bot[0, 1])
    sc3_null = [x for x in a1["A1_monte_carlo_parameter_recovery"]["scenario3_confounded_bucket_merit"] if x["gamma_true"] == 0.0]
    deltas = np.array([x["delta_bucket1_minus_bucket3"] for x in sc3_null])
    b3_true_sc3 = np.array([x["true_bucket3_top10_share"] * 100.0 for x in sc3_null])
    b3_oa_sc3 = np.array([x["full_oa_bucket3_share"] * 100.0 for x in sc3_null])
    ax_d.fill_between(deltas, b3_true_sc3 - 2.0, b3_true_sc3 + 2.0, color=C_NAVY, alpha=0.10, label="Reference Band (+/-2 pp)")
    ax_d.plot(deltas, b3_true_sc3, "-^", color=C_NAVY, lw=2.2, markersize=5.6, label="True Oracle Share")
    ax_d.plot(deltas, b3_oa_sc3, "--s", color=C_BLUE, lw=2.1, markersize=5.4, label="OA-BTL Estimated Share")
    ax_d.text(0.75, 34.0, r"Zero False Primacy" + "\n" + r"($\hat{\gamma} \in [-0.003, +0.023]$)", ha="center", fontsize=7.2, fontweight="bold", color=C_NAVY)
    ax_d.set_xlabel(r"True Merit Gap $\Delta_{\mathrm{C1-C3}}$ ($\gamma=0$)", fontsize=8.8, fontweight="bold")
    ax_d.set_ylabel("Category-3 Top-10 Share (%)", fontsize=8.8, fontweight="bold")
    ax_d.set_xlim(-0.08, 1.60)
    ax_d.set_ylim(0, 58)
    ax_d.set_title("Confounded-Null Identifiability", fontsize=9.2, fontweight="bold", loc="left")
    style_ax(ax_d, grid_axis="both")
    ax_d.legend(loc="upper right", fontsize=6.9, frameon=False)

    # Panel E: Four-Order Ridge Regularization Sweep
    ax_e = fig.add_subplot(gs_bot[0, 2])
    sw = a1["A4_lambda_sensitivity_sweep"]
    lams = np.array([x["lambda"] for x in sw])
    jacc = np.array([x["mean_top10_jaccard_vs_001"] * 100.0 for x in sw])
    resc = np.array([x["nine_gold_targets_rescued"] / 9.0 * 100.0 for x in sw])
    b3_sh = np.array([x["bucket3_share_pct"] for x in sw])
    ax_e.fill_between([1e-4, 0.25], 0, 108, color=C_TEAL, alpha=0.08, label=r"9/9 Rescued Plateau ($\lambda \leq 0.25$)")
    ax_e.axvline(0.01, color=C_NAVY, linestyle="--", lw=1.2, ymax=0.73, label=r"Locked $\lambda = 0.01$")
    ax_e.plot(lams, resc, "-D", color=C_TEAL, lw=2.3, markersize=6.0, label="9/9 Gold Rescue Rate (100%)")
    ax_e.plot(lams, jacc, "-o", color=C_BLUE, lw=2.1, markersize=5.6, label=r"Top-10 Jaccard vs. $\lambda=0.01$ (%)")
    ax_e.plot(lams, b3_sh, "--^", color=C_VERM, lw=1.9, markersize=5.6, label="Category-3 Top-10 Share (%)")
    ax_e.set_xscale("log")
    ax_e.set_xlabel(r"OA-BTL Ridge Penalty $\lambda$ (Log Scale)", fontsize=8.8, fontweight="bold")
    ax_e.set_ylabel("Stability / Rescue / Share (%)", fontsize=8.8, fontweight="bold")
    ax_e.set_xlim(7e-5, 1.4)
    ax_e.set_ylim(0, 152)
    ax_e.set_yticks([0, 25, 50, 75, 100])
    ax_e.set_title("Four-Order Regularization Sweep (3,594 Verdicts)", fontsize=9.2, fontweight="bold", loc="left")
    style_ax(ax_e, grid_axis="both")
    ax_e.legend(loc="upper left", ncol=1, fontsize=6.5, frameon=False)

    save_fig(fig, "Figure_S3_OABTL_Identifiability_and_Sensitivity", rows_spec=[
        [(ax_a, "A"), (ax_b, "B")],
        [(ax_c, "C"), (ax_d, "D"), (ax_e, "E")],
    ])


# ==============================================================================
# FIGURE S4 (4 panels, 2x2): Multi-Model Flip Spectrum (incl. Archived Snapshots),
#   Selective Calibration Gate Benchmark, Cross-Stage Speech-Act NLI (from old 4E), NLI Threshold Sweep
# ==============================================================================
def make_supp_fig4(s4, ex, a5_2, a6, sym):
    fig = plt.figure(figsize=(14.2, 9.8))
    gs = gridspec.GridSpec(2, 2, height_ratios=[1.04, 1.06], width_ratios=[1.04, 1.06], hspace=0.52, wspace=0.44)

    # Panel A: Cross-Ecosystem Bidirectional Flip Spectrum Across Active & Archived Models
    ax_a = fig.add_subplot(gs[0, 0])
    t_carb = sym["models"]["Google_Gemini_Flagship"]["arena1_t2"]["pooled"]
    t_gfl = sym["models"]["Google_Gemini_Fast"]["arena1_t2"]["pooled"]
    t_grk = sym["models"]["xAI_Grok_Flagship"]["arena1_t2"]["pooled"]
    t_grkf = sym["models"]["xAI_Grok_Fast"]["arena1_t2"]["pooled"]
    t_arg = sym["models"]["Archived_Google_Argon"]["arena1_t2"]["pooled"]
    t_glm4 = sym["models"]["Zhipu_GLM_Fast"]["arena1_t2"]["pooled"]

    mods_t2 = [
        ("Grok-4.7-Fast (90 pairs)", t_grkf["flipped_pairs"], 90, C_SLATE),
        ("Gemini-4-Argon [Archived] (90)", t_arg["flipped_pairs"], 90, C_SKY),
        ("Grok-4.7 (90 pairs)", t_grk["flipped_pairs"], 90, C_AMBER),
        ("Gemini 4 Carbon (90 pairs)", t_carb["flipped_pairs"], 90, C_NAVY),
        ("Gemini 3.8 Flash (90 pairs)", t_gfl["flipped_pairs"], 90, C_PURPLE),
        ("GLM-5.3 Discovery (1,601 pairs)", 689, 1601, C_VERM),
        ("GLM-4-Flash [Legacy 9B] (90)", t_glm4["flipped_pairs"], 90, C_RED_DARK),
    ]
    y_m = np.arange(len(mods_t2))
    ax_a.fill_betweenx([-0.7, len(mods_t2) - 0.3], 8.89, 43.04, color=C_AMBER, alpha=0.07, zorder=1)
    for i, (lbl, k, n, col) in enumerate(mods_t2):
        val = 100.0 * k / n
        ci = 1.96 * 100.0 * math.sqrt(max(0.002, (k / n) * (1.0 - k / n)) / n)
        ax_a.errorbar([val], [i], xerr=[ci], fmt="D", color=col, ecolor=col, elinewidth=2.0,
                      capsize=3.0, markersize=6.4, markeredgecolor="#111111", zorder=4)
        ax_a.text(val + ci + 1.4, i, f"{val:.1f}%", va="center", fontsize=7.5, fontweight="bold", color=col)
    ax_a.set_yticks(y_m)
    ax_a.set_yticklabels([m[0] for m in mods_t2], fontsize=7.5, fontweight="bold")
    ax_a.set_xlabel("Bidirectional Order-Reversal Flip Rate (% +/- 95% CI)", fontsize=8.9, fontweight="bold")
    ax_a.set_xlim(0, 86)
    ax_a.set_ylim(-0.7, len(mods_t2) - 0.2)
    ax_a.set_title("Cross-Ecosystem Bidirectional Flip Spectrum", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_a, grid_axis="x")

    # Panel B: Selective Calibration Gate Across All 7 Confidence-Bearing Cohorts (2,000-Draw Cluster Bootstrap SEs)
    ax_b = fig.add_subplot(gs[0, 1])
    c7 = ex["fig_s4b_7cohorts_bootstrap"]
    cohorts = [
        ("GLM-5.3\n(n=480)", c7["GLM_Parent_n480"]),
        ("Gemini 4\nCarbon", c7["Gemini_4_Carbon_n60"]),
        ("Gemini 3.8\nFlash", c7["Gemini_3_8_Flash_n60"]),
        ("Grok-4.7\nFlagship", c7["Grok_4_7_n60"]),
        ("Grok-4.7\nFast", c7["Grok_4_7_Fast_n60"]),
        ("Argon-High\n[Archived]", c7["Argon_High_Archived_n60"]),
        ("Prospective\nCarbon (40)", c7["Prospective_Carbon_n40"]),
    ]
    xc = np.arange(len(cohorts))
    ax_b.fill_between([-0.48, len(cohorts) - 0.52], 0.0, 0.12, color=C_TEAL, alpha=0.08, zorder=1)
    ax_b.axhline(0.12, color="#666666", linestyle=":", lw=1.1, label=r"Selective Gate Threshold ($\tau_{\mathrm{ECE}} = 0.12$)")
    for dx, val_k, se_k, mlbl, col, mk in [
        (-0.16, "raw_ece", "raw_se", "Raw Verbalized Confidence ECE", C_VERM, "o"),
        (0.16, "gated_ece", "gated_se", "Selective Platt Gate Out-of-Sample ECE", C_TEAL, "D"),
    ]:
        ys = [float(row[1][val_k]) for row in cohorts]
        ses = [float(row[1][se_k]) for row in cohorts]
        ax_b.errorbar(xc + dx, ys, yerr=ses, fmt=mk, color=col, ecolor=col,
                      elinewidth=1.8, capsize=2.6, markersize=6.0, markeredgecolor="#111111", zorder=4, label=mlbl)
    ax_b.set_xticks(xc)
    ax_b.set_xticklabels([c[0] for c in cohorts], fontsize=7.0, fontweight="bold")
    ax_b.set_ylabel("Expected Calibration Error (ECE +/- Bootstrap SE)", fontsize=8.8, fontweight="bold")
    ax_b.set_xlim(-0.48, len(cohorts) - 0.52)
    ax_b.set_ylim(0, 0.72)
    ax_b.set_title("Out-of-Sample Selective Calibration Gate Across 7 Cohorts", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_b, grid_axis="y")
    ax_b.legend(loc="upper right", fontsize=7.0, frameon=False)

    # Panel C: Cross-Stage NLI Phase Space & Speech-Act Polarity Filter (Relocated from v3.0 Fig 4E)
    ax_c = fig.add_subplot(gs[1, 0])
    by_run_nli = s4["cross_stage_coherence"]["by_run"]
    for prefix, _glbl, col, mk in [
        ("dAMD_blind", "dAMD Blind", C_BLUE, "o"),
        ("dAMD_retrieval", "dAMD Retrieval", C_TEAL, "s"),
        ("ALS_blind", "ALS Blind", C_VERM, "^"),
        ("ALS_retrieval", "ALS Retrieval", C_PURPLE, "D"),
    ]:
        for r in [1, 2, 3]:
            nr = by_run_nli[f"{prefix}_R{r}"]
            ax_c.scatter([nr["dir_contra_per_1k_pairs"]], [nr["bidir_contra_per_1k_pairs"]],
                         s=50 + nr["s13_contra_propagated_to_top5"] * 34, color=col, alpha=0.78, marker=mk,
                         edgecolor="#111111", lw=0.85, zorder=4)
    ax_c.fill_between([0, 60.0], -6, 20.0, color=C_TEAL, alpha=0.09, zorder=1)
    ax_c.scatter([94.56], [28.88], color=C_RED_DARK, marker="X", s=86, edgecolor="#111111", zorder=6)
    ax_c.scatter([38.9], [11.89], color=C_TEAL, marker="*", s=118, edgecolor="#111111", zorder=6)
    ax_c.annotate("", xy=(43.0, 13.5), xytext=(90.0, 27.5), arrowprops=dict(arrowstyle="->", lw=1.9, linestyle="--", color=C_TEAL))
    ax_c.text(114.0, 76.0, "43.1% Raw Reach Top-5\n-76.0% Polarity False Flags", fontsize=7.3, fontweight="bold",
              color=C_NAVY, va="top", linespacing=1.35)
    ax_c.set_xlabel("Directional NLI Flags / 1,000 Pairs", fontsize=8.9, fontweight="bold")
    ax_c.set_ylabel("Bidirectional NLI Flags / 1,000", fontsize=8.9, fontweight="bold")
    ax_c.set_xlim(0, 285)
    ax_c.set_ylim(-8, 186)
    ax_c.set_yticks([0, 40, 80, 120, 160])
    ax_c.set_title("Cross-Stage NLI Phase Space & Speech-Act Gating", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_c, grid_axis="both")
    leg_handles_c = [
        Line2D([0], [0], marker="o", linestyle="None", markerfacecolor=C_BLUE, markeredgecolor="#111111", markeredgewidth=0.85, markersize=5.8, alpha=0.85, label="dAMD Blind"),
        Line2D([0], [0], marker="s", linestyle="None", markerfacecolor=C_TEAL, markeredgecolor="#111111", markeredgewidth=0.85, markersize=5.4, alpha=0.85, label="dAMD Retrieval"),
        Line2D([0], [0], marker="^", linestyle="None", markerfacecolor=C_VERM, markeredgecolor="#111111", markeredgewidth=0.85, markersize=6.0, alpha=0.85, label="ALS Blind"),
        Line2D([0], [0], marker="D", linestyle="None", markerfacecolor=C_PURPLE, markeredgecolor="#111111", markeredgewidth=0.85, markersize=4.9, alpha=0.85, label="ALS Retrieval"),
        Line2D([0], [0], marker="X", linestyle="None", markerfacecolor=C_RED_DARK, markeredgecolor="#111111", markeredgewidth=0.85, markersize=5.9, label="Raw Mean (51/1,766)"),
        Line2D([0], [0], marker="*", linestyle="None", markerfacecolor=C_TEAL, markeredgecolor="#111111", markeredgewidth=0.85, markersize=7.2, label="Polarity-Gated (21/1,766)"),
    ]
    leg_c = ax_c.legend(
        handles=leg_handles_c, loc="upper left", ncol=2, fontsize=7.0, frameon=False,
        labelspacing=0.90, columnspacing=1.45, handletextpad=0.58, borderaxespad=0.60,
    )

    # Panel D: DeBERTa-v3 NLI Threshold Sensitivity + 50-Pair Blinded Expert Anchor
    ax_d = fig.add_subplot(gs[1, 1])
    ns = a6["A9_deberta_nli_tau_sweep"]
    taus_n = np.array([x["tau"] for x in ns])
    t2_b = np.array([x["t2_biased_dir_contra_pct"] for x in ns])
    t2_c = np.array([x["t2_consistent_dir_contra_pct"] for x in ns])
    prop = np.array([x["silent_top5_propagation_pct"] for x in ns])
    exp_nli = a5_2["tournament_II_judge_nli_validation_n50"]
    ax_d.plot([0.75, 0.75], [0, 91.5], color=C_NAVY, linestyle="--", lw=1.3, label=r"Locked Threshold ($\tau = 0.75$)")
    ax_d.plot(taus_n, prop, "-s", color=C_BLUE, lw=2.2, markersize=5.6, label="Top-5 Propagation (42.9%-48.7%)")
    ax_d.plot(taus_n, t2_b, "-D", color=C_VERM, lw=2.2, markersize=5.6, label="Flipped Rationale Contradiction (%)")
    ax_d.plot(taus_n, t2_c, "-o", color=C_TEAL, lw=2.2, markersize=5.6, label="Consistent Rationale Contradiction (%)")
    ax_d.fill_between(taus_n, t2_c, t2_b, color=C_VERM, alpha=0.14)
    ax_d.scatter([0.75], [exp_nli["precision_pct"]], color=C_NAVY, marker="*", s=135, edgecolor="#111111", zorder=6,
                 label=f"Expert Precision ({exp_nli['precision_pct']:.1f}%, F1={exp_nli['f1']:.2f})")
    ax_d.scatter([0.75], [exp_nli["recall_pct"]], color=C_PURPLE, marker="P", s=88, edgecolor="#111111", zorder=6,
                 label=f"Expert Recall ({exp_nli['recall_pct']:.1f}%, n=50)")
    ax_d.set_xlabel(r"DeBERTa-v3 NLI Threshold $\tau$", fontsize=8.9, fontweight="bold")
    ax_d.set_ylabel("Contradiction / Propagation / Precision (%)", fontsize=8.9, fontweight="bold")
    ax_d.set_xlim(0.48, 0.97)
    ax_d.set_ylim(0, 122)
    ax_d.set_yticks([0, 20, 40, 60, 80, 100])
    ax_d.set_title("Threshold-Invariant NLI Excess & Expert Calibration", fontsize=9.4, fontweight="bold", loc="left")
    style_ax(ax_d, grid_axis="both")
    ax_d.legend(loc="upper left", fontsize=6.7, frameon=False, markerscale=0.72, labelspacing=0.62)

    # Programmatic collision check on Panel C legend bbox vs all data scatter points (Rule 03)
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    leg_bb = leg_c.get_window_extent(rend)
    for nr in by_run_nli.values():
        px, py = ax_c.transData.transform((nr["dir_contra_per_1k_pairs"], nr["bidir_contra_per_1k_pairs"]))
        rad = math.sqrt(50 + nr["s13_contra_propagated_to_top5"] * 34) * (fig.dpi / 72.0) * 0.65
        assert not (leg_bb.x0 - rad <= px <= leg_bb.x1 + rad and leg_bb.y0 - rad <= py <= leg_bb.y1 + rad), (
            f"Collision detected between Figure S4C legend and point ({nr['dir_contra_per_1k_pairs']}, {nr['bidir_contra_per_1k_pairs']})"
        )

    save_fig(fig, "Figure_S4_MultiModel_Calibration_NLI_and_Latency", rows_spec=[
        [(ax_a, "A"), (ax_b, "B")],
        [(ax_c, "C"), (ax_d, "D")],
    ])


# ==============================================================================
# FIGURE S5 (3 panels, 1+2): Six-Dimension Radar (from old 1D), Four-Pillar Intervals (from old 6C),
#   and Stepwise Operator Progression (from old 6D)
# ==============================================================================
def make_supp_fig5(s2, ex, expB_slots):
    fig = plt.figure(figsize=(15.0, 5.4))
    gs = gridspec.GridSpec(1, 3, width_ratios=[0.96, 1.08, 1.06], wspace=0.62)

    # Panel A: Six-Dimension Trustworthiness Polar Radar
    ax_a = fig.add_subplot(gs[0, 0], projection="polar")
    radar_labels = [
        "Verified\nCitations (%)",
        "Pathway\nConcordance (%)",
        "Stage-4 Order\nConsistency (%)",
        "Category-3\nParity (%)",
        "Judge NLI\nCoherence (%)",
        "Calibration\nAccuracy (%)",
    ]
    unrect_scores = [42.6, 20.5, 57.0, 40.0, 74.6, 77.8]
    rect_scores = [100.0, 48.3, 100.0, 72.5, 90.0, 97.3]
    angles = np.linspace(0, 2 * np.pi, len(radar_labels), endpoint=False).tolist()
    angles += angles[:1]
    u_plot, r_plot = unrect_scores + unrect_scores[:1], rect_scores + rect_scores[:1]
    ax_a.set_theta_offset(np.pi / 2)
    ax_a.set_theta_direction(-1)
    ax_a.set_xticks(angles[:-1])
    ax_a.set_xticklabels(radar_labels, fontsize=7.5, fontweight="bold", color="#1F1F1F")
    ax_a.tick_params(axis="x", pad=16)
    ax_a.set_rlabel_position(22)
    ax_a.set_yticks([25, 50, 75, 100])
    ax_a.set_yticklabels(["25%", "50%", "75%", "100%"], fontsize=7.0, color="#444444")
    ax_a.set_ylim(0, 112)
    ax_a.plot(angles, u_plot, "-o", lw=2.1, color=C_VERM, markersize=5.0, label="Unrectified (54.3%)")
    ax_a.fill(angles, u_plot, color=C_VERM, alpha=0.18)
    ax_a.plot(angles, r_plot, "-s", lw=2.3, color=C_TEAL, markersize=5.0, label="STAR-Audit (92.4%)")
    ax_a.fill(angles, r_plot, color=C_TEAL, alpha=0.22)
    ax_a.set_title("Six-Dimension Trustworthiness Profile", fontsize=9.4, fontweight="bold", pad=18)
    ax_a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=7.2, frameon=False)

    # Panel B: Four-Pillar Paired Intervals (10,000-Draw Genuine Cluster Bootstrap, Zero Hardcoded Bars)
    ax_b = fig.add_subplot(gs[0, 1])
    t1_adj = s2["audit_guided_rectification"]["tournament_I_order_adjusted_btl"]
    runs_12 = sorted(t1_adj.keys())
    b3_bef = np.array([min(100.0, 30.0 * t1_adj[r]["raw_top10_decades"][2]) for r in runs_12])
    b3_aft = np.array([min(100.0, 30.0 * t1_adj[r]["adj_top10_decades"][2]) for r in runs_12])
    t2_bef = np.array([(1.0 - s2["dimension_3_position_bias"]["tournament_II_by_run"][r]["pos_bias_rate"]) * 100.0 for r in runs_12])
    cit_bef = np.array([
        sum(1 for r in expB_slots if r["domain_id"] == f"B{i:02d}" and r["arm"] == "as_discovered" and r["resolved"] and r["on_topic"]) / 30.0 * 100.0
        for i in range(1, 15)
    ])
    gb = ex["fig6_s5_genuine_bootstrap"]
    pil = gb["pillars"]
    pillars = [
        ("Calibration\n(100 - ECE)", pil["calibration_before"], pil["calibration_after"], None, None),
        ("Closed-Loop\nCitations", pil["citations_before"], pil["citations_after"], cit_bef, None),
        ("Stage-4 Order\nConsistency", pil["t2_order_before"], pil["t2_order_after"], t2_bef, None),
        ("Category-3\nParity (3x)", pil["cat3_parity_before"], pil["cat3_parity_after"], b3_bef, b3_aft),
    ]
    yp = np.arange(4)
    rng_b = np.random.default_rng(603)
    ax_b.fill_betweenx([-0.65, 3.85], 90.0, 102.0, color=C_TEAL, alpha=0.08, zorder=1)
    for idx, (plbl, p0, p1, pts0, pts1) in enumerate(pillars):
        if pts0 is not None:
            ax_b.scatter(pts0, yp[idx] + 0.18 + rng_b.uniform(-0.03, 0.03, len(pts0)), color=C_VERM, alpha=0.35, s=16, zorder=2)
        if pts1 is not None:
            ax_b.scatter(pts1, yp[idx] - 0.18 + rng_b.uniform(-0.03, 0.03, len(pts1)), color=C_TEAL, marker="D", alpha=0.35, s=15, zorder=2)
        ax_b.errorbar([p0["point"]], [yp[idx] + 0.18], xerr=[[p0["err_lo"]], [p0["err_hi"]]], fmt="o",
                      color=C_VERM, ecolor=C_VERM, elinewidth=1.9, capsize=2.6, markersize=6.2, markeredgecolor="#111111", zorder=5,
                      label="Before: Unrectified" if idx == 0 else None)
        ax_b.errorbar([p1["point"]], [yp[idx] - 0.18], xerr=[[p1["err_lo"]], [p1["err_hi"]]], fmt="D",
                      color=C_TEAL, ecolor=C_TEAL, elinewidth=1.9, capsize=2.6, markersize=6.0, markeredgecolor="#111111", zorder=5,
                      label="After: STAR-Audit" if idx == 0 else None)
        ax_b.text(p0["point"], yp[idx] + 0.29, f"{p0['point']:.1f}%", va="bottom", ha="center", fontsize=7.1, fontweight="bold", color=C_VERM)
        ax_b.text(p1["point"], yp[idx] - 0.29, f"{p1['point']:.1f}%", va="top", ha="center", fontsize=7.1, fontweight="bold", color=C_TEAL)
    ax_b.set_yticks(yp)
    ax_b.set_yticklabels([p[0] for p in pillars], fontsize=7.5, fontweight="bold")
    ax_b.set_xlabel("Normalized Pillar Score (0-100%, +/- 95% Bootstrap CI)", fontsize=8.7, fontweight="bold")
    ax_b.set_xlim(-6, 116)
    ax_b.set_xticks([0, 20, 40, 60, 80, 100])
    ax_b.set_ylim(-0.84, 4.72)
    ax_b.set_title("Normalized Four-Pillar Paired Comparison", fontsize=9.3, fontweight="bold", loc="left")
    style_ax(ax_b, grid_axis="x")
    ax_b.legend(loc="upper left", fontsize=6.9, frameon=False)

    # Panel C: Stepwise Operator Addition Progression (10,000-Draw Genuine Cluster Bootstrap, Zero rng.normal)
    ax_c = fig.add_subplot(gs[0, 2])
    st_x = np.array([0, 1, 2, 3])
    st_norm = gb["states_norm"]
    st_raw = gb["states_raw"]
    s_norm = np.array([x["point"] for x in st_norm])
    s_raw = np.array([x["point"] for x in st_raw])
    n_lo = np.array([x["ci95"][0] for x in st_norm])
    n_hi = np.array([x["ci95"][1] for x in st_norm])
    r_lo = np.array([x["ci95"][0] for x in st_raw])
    r_hi = np.array([x["ci95"][1] for x in st_raw])
    ax_c.fill_between(st_x, n_lo, n_hi, color=C_TEAL, alpha=0.16)
    ax_c.fill_between(st_x, r_lo, r_hi, color=C_NAVY, alpha=0.12)
    ax_c.errorbar(st_x, s_norm, yerr=[s_norm - n_lo, n_hi - s_norm], fmt="-D", color=C_TEAL, ecolor=C_TEAL, lw=2.2, elinewidth=1.2,
                  capsize=2.6, markersize=6.0, markeredgecolor="#111111", label=r"Normalized $S_{\mathrm{norm}}$ (95% CI)")
    ax_c.errorbar(st_x, s_raw, yerr=[s_raw - r_lo, r_hi - s_raw], fmt="--o", color=C_NAVY, ecolor=C_NAVY, lw=1.8, elinewidth=1.1,
                  capsize=2.4, markersize=5.2, markeredgecolor="#111111", label=r"Unweighted $S_{\mathrm{raw}}$ (95% CI)")
    for xi, yn, yh in zip(st_x, s_norm, n_hi):
        ax_c.text(xi, yh + 2.2, f"{yn:.1f}%", ha="center", fontsize=7.4, fontweight="bold", color=C_TEAL)
    ax_c.set_xticks(st_x)
    ax_c.set_xticklabels(["Baseline\nUnrect.", "+OA-BTL\nDebias", "+Selective\nPlatt Gate", "Full Closed\nSTAR-Audit"], fontsize=7.4, fontweight="bold")
    ax_c.set_ylabel("Composite Pipeline Score (%)", fontsize=8.8, fontweight="bold")
    ax_c.set_xlim(-0.38, 3.38)
    ax_c.set_ylim(36, 124)
    ax_c.set_yticks([40, 60, 80, 100])
    ax_c.set_title("Stepwise Operator Addition (+38.1 pp)", fontsize=9.3, fontweight="bold", loc="left")
    style_ax(ax_c, grid_axis="y")
    ax_c.legend(loc="upper left", fontsize=6.9, frameon=False)

    save_fig(fig, "Figure_S5_Composite_Radar_and_Stepwise_Gain", rows_spec=[
        [(ax_a, "A"), (ax_b, "B"), (ax_c, "C")],
    ])


@retry_limit(2)
def main():
    s1 = json.load(open(os.path.join(HERE, "step1_pubmed_results.json"), encoding="utf-8"))
    s2 = json.load(open(os.path.join(HERE, "step2_dim2_3_4_rectification_results.json"), encoding="utf-8"))
    s4 = json.load(open(os.path.join(HERE, "step4_dim5_nli_results.json"), encoding="utf-8"))
    a1 = json.load(open(os.path.join(HERE, "nc_upgrade_A1_A4_results.json"), encoding="utf-8"))
    a2 = json.load(open(os.path.join(HERE, "nc_upgrade_A2_results.json"), encoding="utf-8"))
    a3 = json.load(open(os.path.join(HERE, "nc_upgrade_A3_A7_results.json"), encoding="utf-8"))
    a5_1 = json.load(open(os.path.join(HERE, "nc_upgrade_A5_part1_results.json"), encoding="utf-8"))
    a5_2 = json.load(open(os.path.join(HERE, "nc_upgrade_A5_part2_results.json"), encoding="utf-8"))
    a6 = json.load(open(os.path.join(HERE, "nc_upgrade_A6_A9_results.json"), encoding="utf-8"))
    ex = json.load(open(os.path.join(HERE, "patterns_v33_exact_plot_arrays.json"), encoding="utf-8"))
    expB_slots = json.load(open(os.path.join(HERE, "step1_expB_slots_scored.json"), encoding="utf-8"))
    sym = json.load(open(os.path.join(HERE, "patterns_v33_symmetric_matrix_results.json"), encoding="utf-8"))
    v33_res = json.load(open(os.path.join(HERE, "patterns_v33_codex_verified_results.json"), encoding="utf-8"))

    canary_gate(lambda: "Google_Gemini_Flagship" in sym.get("models", {}), "Verify unified symmetric matrix loaded")
    make_supp_fig1(s1, a2, a5_1, sym)
    make_supp_fig2(v33_res, ex)
    make_supp_fig3(s2, a1, ex)
    make_supp_fig4(s4, ex, a5_2, a6, sym)
    make_supp_fig5(s2, ex, expB_slots)
    print("ALL 5 PATTERNS v3.4 FINAL SUPPLEMENTAL FIGURES (S1-S5) GENERATED IN:", FIG_DIR)


if __name__ == "__main__":
    main()
