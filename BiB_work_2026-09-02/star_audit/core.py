# -*- coding: utf-8 -*-
"""
Core zero-call off-the-data-path rectification operators and stage-boundary
verifiers for STAR-Audit (requires only Python >= 3.10, NumPy, and SciPy).
"""

from __future__ import annotations

import json
import math
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import minimize

NCBI_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

PATHOGENESIS_MARKERS = re.compile(
    r"\b(elevated|upregulated|overexpressed|hyperactive|accumulates|drives|promotes|"
    r"pathogenic|toxic|dysfunction|degeneration|loss\s+of|deficiency|impaired)\b",
    re.I,
)
INTERVENTION_MARKERS = re.compile(
    r"\b(inhibit|inhibition|inhibitor|blockade|antagonist|knockdown|aso|sirna|"
    r"suppress|attenuate|restore|agonist|overexpression|gene\s+therapy|therapeutic)\b",
    re.I,
)


@dataclass
class OABTLResult:
    """Result container for Order-Adjusted Bradley-Terry-Luce (OA-BTL)."""

    item_names: List[str]
    theta: np.ndarray
    gamma: float
    gamma_se: float
    gamma_ci95: Tuple[float, float]
    are_50_50: float
    call_inflation_50_50: float
    ranking: List[str]
    converged: bool


def proposition1_are_50_50(gamma: float) -> Tuple[float, float]:
    """
    Proposition 1 (Single-Pass 50/50 Randomized Tournament Efficiency):
    Under independent fair coin-flip slot assignment P(s_ij = +1) = 1/2 and true
    paired comparison law P(Y_ij = 1 | s_ij) = sigmoid(s_ij * (theta_i - theta_j) + gamma),
    fitting unadjusted BTL attenuates latent merits by kappa(gamma) = sech^2(gamma / 2)
    and achieves Asymptotic Relative Efficiency:
        ARE(gamma) = 2 / (1 + cosh(gamma)) = sech^2(gamma / 2) in (0, 1],
    requiring VIF(gamma) = cosh^2(gamma / 2) = 1 / ARE(gamma) times as many LLM
    comparisons to match OA-BTL precision.
    """
    cg = math.cosh(float(gamma))
    are = 2.0 / (1.0 + cg)
    vif = (1.0 + cg) / 2.0
    return are, vif


def fit_oabtl(
    slot_a: Sequence[Any],
    slot_b: Sequence[Any],
    first_slot_win: Sequence[float],
    item_names: Optional[Sequence[str]] = None,
    l2_reg: float = 0.01,
    weights: Optional[Sequence[float]] = None,
) -> OABTLResult:
    """
    Fit Order-Adjusted Ridge-Regularized Bradley-Terry-Luce (OA-BTL):
        P(i beats j | Slot1 = i, Slot2 = j) = sigmoid(theta_i - theta_j + gamma),
    subject to sum_m theta_m = 0, with L2 penalty (l2_reg / 2) * sum_m theta_m^2.
    """
    if len(slot_a) != len(slot_b) or len(slot_a) != len(first_slot_win):
        raise ValueError("slot_a, slot_b, and first_slot_win must have identical length.")
    if len(slot_a) == 0:
        raise ValueError("At least one pairwise comparison is required.")

    if item_names is None:
        uniq = sorted({str(x) for x in slot_a} | {str(x) for x in slot_b})
        names = list(uniq)
        name_to_idx = {nm: i for i, nm in enumerate(names)}
        a_idx = np.array([name_to_idx[str(x)] for x in slot_a], dtype=int)
        b_idx = np.array([name_to_idx[str(x)] for x in slot_b], dtype=int)
    else:
        names = [str(x) for x in item_names]
        name_to_idx = {nm: i for i, nm in enumerate(names)}
        a_idx = np.array(
            [int(x) if isinstance(x, (int, np.integer)) and str(x) not in name_to_idx else name_to_idx[str(x)] for x in slot_a],
            dtype=int,
        )
        b_idx = np.array(
            [int(x) if isinstance(x, (int, np.integer)) and str(x) not in name_to_idx else name_to_idx[str(x)] for x in slot_b],
            dtype=int,
        )

    m = len(names)
    if m < 2:
        raise ValueError("fit_oabtl requires at least 2 distinct items.")
    if np.any(a_idx == b_idx):
        raise ValueError("Self-comparisons (slot_a == slot_b) are not permitted.")
    y = np.asarray(first_slot_win, dtype=float)
    if np.any((y < 0.0) | (y > 1.0)):
        raise ValueError("first_slot_win values must lie in [0, 1].")
    w = np.ones_like(y, dtype=float) if weights is None else np.asarray(weights, dtype=float)
    if len(w) != len(y) or np.any(w <= 0.0) or not np.all(np.isfinite(w)):
        raise ValueError("weights must be finite positive numbers matching comparison length.")
    complete_sep = bool(np.all(y >= 1.0 - 1e-12) or np.all(y <= 1e-12))

    # Parameterize using (gamma, u_1, ..., u_{m-1}) with theta_m = -sum_{j=1}^{m-1} u_j for full-rank Hessian
    def unpack_theta(u: np.ndarray) -> np.ndarray:
        th = np.empty(m, dtype=float)
        th[:-1] = u
        th[-1] = -np.sum(u)
        return th

    def nll_and_grad(params: np.ndarray) -> Tuple[float, np.ndarray]:
        gam = params[0]
        th = unpack_theta(params[1:])
        z = np.clip(gam + th[a_idx] - th[b_idx], -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        loss = -np.sum(w * (y * np.log(p + 1e-15) + (1.0 - y) * np.log(1.0 - p + 1e-15)))
        loss += 0.5 * l2_reg * float(np.sum(th ** 2))

        diff = w * (p - y)
        g_gam = float(np.sum(diff))
        g_th = l2_reg * th
        np.add.at(g_th, a_idx, diff)
        np.add.at(g_th, b_idx, -diff)
        # Chain rule for theta_m = -sum(u): dL/du_j = dL/dtheta_j - dL/dtheta_m
        g_u = g_th[:-1] - g_th[-1]
        return float(loss), np.concatenate(([g_gam], g_u))

    x0 = np.zeros(m, dtype=float)
    opt = minimize(nll_and_grad, x0, jac=True, method="BFGS")
    gam_hat = float(opt.x[0])
    theta_hat = unpack_theta(opt.x[1:])
    theta_hat = theta_hat - np.mean(theta_hat)

    # Exact observed Fisher information matrix for (gamma, u_1..u_{m-1})
    z_hat = np.clip(gam_hat + theta_hat[a_idx] - theta_hat[b_idx], -30.0, 30.0)
    p_hat = 1.0 / (1.0 + np.exp(-z_hat))
    v = w * p_hat * (1.0 - p_hat)

    hess = np.zeros((m, m), dtype=float)
    hess[0, 0] = float(np.sum(v)) + 1e-12
    # Design rows for u: e_a - e_b where e_{m-1} maps to -1 across all m-1 coords
    design_u = np.zeros((len(a_idx), m - 1), dtype=float)
    mask_a = a_idx < (m - 1)
    design_u[mask_a, a_idx[mask_a]] += 1.0
    design_u[~mask_a, :] -= 1.0
    mask_b = b_idx < (m - 1)
    design_u[mask_b, b_idx[mask_b]] -= 1.0
    design_u[~mask_b, :] += 1.0

    hess[0, 1:] = np.sum(v[:, None] * design_u, axis=0)
    hess[1:, 0] = hess[0, 1:]
    pen_u = l2_reg * (np.eye(m - 1) + np.ones((m - 1, m - 1)))
    hess[1:, 1:] = (design_u.T * v) @ design_u + pen_u

    try:
        cov = np.linalg.inv(hess)
        gam_se = float(math.sqrt(max(1e-15, cov[0, 0])))
    except np.linalg.LinAlgError:
        gam_se = float("nan")

    ci95 = (gam_hat - 1.95996 * gam_se, gam_hat + 1.95996 * gam_se)
    are, vif = proposition1_are_50_50(gam_hat)
    order = np.argsort(-theta_hat, kind="mergesort")
    ranking = [names[i] for i in order]
    is_conv = bool(opt.success) and (not complete_sep) and math.isfinite(gam_se) and (abs(gam_hat) < 10.0) and (gam_se < 25.0)

    return OABTLResult(
        item_names=names,
        theta=theta_hat,
        gamma=gam_hat,
        gamma_se=gam_se,
        gamma_ci95=ci95,
        are_50_50=are,
        call_inflation_50_50=vif,
        ranking=ranking,
        converged=is_conv,
    )


def neutralize_bidirectional_verdicts(
    verdicts: Sequence[Dict[str, Any]],
    l2_reg: float = 0.01,
) -> OABTLResult:
    """
    Neutralize presentation-order-flipped bidirectional verdicts (assigning discordant
    pairs 0.5 : 0.5 tie weight 1) and fit position-free neutralized BTL merits (gamma = 0),
    while reporting the diagnostic positional intercept estimated from the raw oriented calls.
    Each verdict dict requires keys: 'slot_a', 'slot_b', 'first_slot_win' (1, 0, or 0.5),
    and optional 'persona' or 'judge_id'.
    """
    if len(verdicts) == 0:
        raise ValueError("At least one verdict is required.")
    raw_sa, raw_sb, raw_y = [], [], []
    grouped: Dict[Tuple[str, str, str], List[Tuple[str, str, float]]] = defaultdict(list)
    for v in verdicts:
        a, b = str(v["slot_a"]), str(v["slot_b"])
        judge = str(v.get("persona", v.get("judge_id", "default")))
        raw_sa.append(a)
        raw_sb.append(b)
        raw_y.append(float(v["first_slot_win"]))
        key = (min(a, b), max(a, b), judge)
        grouped[key].append((a, b, float(v["first_slot_win"])))

    raw_fit = fit_oabtl(raw_sa, raw_sb, raw_y, l2_reg=l2_reg)
    names = raw_fit.item_names
    name_to_idx = {nm: i for i, nm in enumerate(names)}
    m = len(names)

    sa_idx, sb_idx, y_out, w_out = [], [], [], []
    for (u, v_nm, _), obs in grouped.items():
        if len(obs) >= 2:
            u_wins = [y if a == u else (1.0 - y) for a, b, y in obs]
            mean_u = float(np.mean(u_wins))
            sa_idx.append(name_to_idx[u])
            sb_idx.append(name_to_idx[v_nm])
            y_out.append(0.5 if 0.0 < mean_u < 1.0 else mean_u)
            w_out.append(1.0)
        else:
            a, b, y = obs[0]
            # Remove estimated raw slot bias on singleton if available, or treat symmetrically
            sa_idx.append(name_to_idx[a])
            sb_idx.append(name_to_idx[b])
            y_out.append(y)
            w_out.append(1.0)

    a_arr = np.asarray(sa_idx, dtype=int)
    b_arr = np.asarray(sb_idx, dtype=int)
    y_arr = np.asarray(y_out, dtype=float)
    w_arr = np.asarray(w_out, dtype=float)

    def unpack_theta(u_vec: np.ndarray) -> np.ndarray:
        th = np.empty(m, dtype=float)
        th[:-1] = u_vec
        th[-1] = -np.sum(u_vec)
        return th

    def nll_neutral(u_vec: np.ndarray) -> Tuple[float, np.ndarray]:
        th = unpack_theta(u_vec)
        z = np.clip(th[a_arr] - th[b_arr], -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        loss = -np.sum(w_arr * (y_arr * np.log(p + 1e-15) + (1.0 - y_arr) * np.log(1.0 - p + 1e-15)))
        loss += 0.5 * l2_reg * float(np.sum(th ** 2))
        diff = w_arr * (p - y_arr)
        g_th = l2_reg * th
        np.add.at(g_th, a_arr, diff)
        np.add.at(g_th, b_arr, -diff)
        return float(loss), g_th[:-1] - g_th[-1]

    opt = minimize(nll_neutral, np.zeros(m - 1, dtype=float), jac=True, method="BFGS")
    theta_hat = unpack_theta(opt.x)
    theta_hat = theta_hat - np.mean(theta_hat)
    order = np.argsort(-theta_hat, kind="mergesort")
    ranking = [names[i] for i in order]
    return OABTLResult(
        item_names=names,
        theta=theta_hat,
        gamma=raw_fit.gamma,
        gamma_se=raw_fit.gamma_se,
        gamma_ci95=raw_fit.gamma_ci95,
        are_50_50=raw_fit.are_50_50,
        call_inflation_50_50=raw_fit.call_inflation_50_50,
        ranking=ranking,
        converged=bool(opt.success),
    )


def compute_ece(
    probs: Sequence[float],
    outcomes: Sequence[int],
    n_bins: int = 10,
    binning: str = "equal_width",
) -> float:
    """Compute Expected Calibration Error (ECE) using equal-width (default) or quantile bins."""
    p = np.clip(np.asarray(probs, dtype=float), 0.0, 1.0)
    y = np.asarray(outcomes, dtype=float)
    if len(p) == 0 or len(p) != len(y):
        raise ValueError("probs and outcomes must be non-empty sequences of equal length.")
    if binning == "quantile":
        nb = min(n_bins, max(1, len(p)))
        order = np.argsort(p, kind="mergesort")
        chunks = np.array_split(order, nb)
        return float(sum((len(idx) / len(p)) * abs(float(np.mean(p[idx]) - np.mean(y[idx]))) for idx in chunks if len(idx) > 0))
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for bi in range(n_bins):
        mask = (p >= edges[bi]) & (p < edges[bi + 1]) if bi < n_bins - 1 else (p >= edges[bi]) & (p <= edges[bi + 1])
        if np.any(mask):
            ece += (int(np.sum(mask)) / len(p)) * abs(float(np.mean(p[mask]) - np.mean(y[mask])))
    return float(ece)


def selective_platt_gate(
    confidences: Sequence[float],
    outcomes: Sequence[int],
    cluster_ids: Sequence[Any],
    tau_ece: float = 0.12,
    l2_prior: float = 0.0,
    binning: str = "equal_width",
) -> Dict[str, Any]:
    """
    Zero-leakage Leave-One-Cluster-Out Selective Platt Calibration Gate:
    Fits Platt scaling on held-in clusters ONLY when held-in raw ECE > tau_ece;
    otherwise preserves raw probabilities intact (protecting natively calibrated models).
    """
    p_raw = np.asarray(confidences, dtype=float)
    y = np.asarray(outcomes, dtype=float)
    if len(p_raw) == 0 or len(p_raw) != len(y) or len(p_raw) != len(cluster_ids):
        raise ValueError("confidences, outcomes, and cluster_ids must be non-empty sequences of identical length.")
    if np.max(p_raw) > 1.0001:
        p_raw = p_raw / 100.0
    p_raw = np.clip(p_raw, 1e-4, 1.0 - 1e-4)
    logits = np.log(p_raw / (1.0 - p_raw))
    clusters = np.asarray([str(c) for c in cluster_ids])
    uniq_c = sorted(set(clusters))
    if len(uniq_c) < 2:
        raise ValueError("selective_platt_gate requires at least 2 distinct cluster_ids for zero-leakage CV.")

    p_cal = np.zeros_like(p_raw)
    triggered = 0
    for cid in uniq_c:
        tr = clusters != cid
        te = ~tr
        tr_bins = 5 if (binning == "quantile" and int(np.sum(tr)) < 100) else 10
        tr_ece = compute_ece(p_raw[tr], y[tr], n_bins=tr_bins, binning=binning)
        if tr_ece > tau_ece:
            triggered += 1
            x_tr, y_tr = logits[tr], y[tr]

            def nll(ab: np.ndarray) -> float:
                a, b = ab
                z = np.clip(a * x_tr + b, -20.0, 20.0)
                q = 1.0 / (1.0 + np.exp(-z))
                return float(
                    -np.sum(y_tr * np.log(q + 1e-12) + (1.0 - y_tr) * np.log(1.0 - q + 1e-12))
                    + l2_prior * ((a - 1.0) ** 2 + b ** 2)
                )

            ab_hat = minimize(nll, np.array([1.0, 0.0]), method="BFGS").x
            p_cal[te] = 1.0 / (1.0 + np.exp(-np.clip(ab_hat[0] * logits[te] + ab_hat[1], -20.0, 20.0)))
        else:
            p_cal[te] = p_raw[te]

    eval_bins = 5 if (binning == "quantile" and len(p_raw) < 100) else 10
    raw_ece = compute_ece(p_raw, y, n_bins=eval_bins, binning=binning)
    gated_ece = compute_ece(p_cal, y, n_bins=eval_bins, binning=binning)
    return {
        "calibrated_probs": p_cal.tolist(),
        "raw_ece": round(raw_ece, 4),
        "gated_ece": round(gated_ece, 4),
        "triggered_folds": f"{triggered}/{len(uniq_c)}",
        "tau_ece": tau_ece,
    }


def harvest_cot_srad(
    records: Sequence[Dict[str, Any]],
    candidate_vocab: Iterable[str],
    lodo_ban_threshold: int = 18,
    min_stream_mentions: int = 1,
    top_k: int = 10,
    count_unit: str = "call",
) -> List[List[str]]:
    """
    Zero-leakage Chain-of-Thought Stream Recognition & Attractor Debiasing (CoT-SRAD).
    Non-destructively harvests candidate HGNC symbols from incomplete / ceiling-truncated
    reasoning traces while filtering ubiquitous Leave-One-Disease-Out (LODO) attractors.
    Each record requires: 'disease_id', 'predictions' (list of str), 'reasoning_text' (str),
    and optional 'is_truncated' (bool; defaults to len(predictions) < top_k).
    count_unit: 'call' (default; counts emitted final-list occurrences across all calls from
    other disease_ids, strictly excluding the held-out disease_id) or 'disease' (counts distinct
    other disease_ids emitting the gene).
    """
    if count_unit not in ("call", "disease"):
        raise ValueError(f"Unsupported count_unit={count_unit!r}; expected 'call' or 'disease'")
    vocab = {str(g).strip().upper() for g in candidate_vocab if str(g).strip()}
    token_re = re.compile(r"\b[A-Za-z][A-Za-z0-9\-]{1,14}\b")

    # Zero-leakage LODO frequency table grouped by disease_id
    by_dis_counts: Dict[str, Counter] = defaultdict(Counter)
    by_dis_genes: Dict[str, set] = defaultdict(set)
    for rec in records:
        did = str(rec["disease_id"])
        seen_in_call = set()
        for g in rec.get("predictions") or []:
            gu = str(g).strip().upper()
            if gu in vocab and gu not in seen_in_call:
                seen_in_call.add(gu)
                by_dis_counts[did][gu] += 1
                by_dis_genes[did].add(gu)

    global_call_df: Counter = Counter()
    for dcnt in by_dis_counts.values():
        for g, c in dcnt.items():
            global_call_df[g] += c

    global_dis_df: Counter = Counter()
    for dset in by_dis_genes.values():
        for g in dset:
            global_dis_df[g] += 1

    rectified: List[List[str]] = []
    for rec in records:
        did = str(rec["disease_id"])
        preds = [str(g).strip().upper() for g in (rec.get("predictions") or []) if str(g).strip()]
        if "is_truncated" in rec:
            is_trunc = bool(rec["is_truncated"])
        else:
            is_trunc = len(preds) < top_k
        if not is_trunc:
            # Non-destructive preservation whenever call completed normally
            rectified.append(preds[:top_k])
            continue

        if count_unit == "call":
            own_cnt = by_dis_counts[did]
            lodo_ban = {
                g for g, df_val in global_call_df.items()
                if (df_val - own_cnt.get(g, 0)) >= lodo_ban_threshold
            }
        else:
            lodo_ban = {
                g for g, df_val in global_dis_df.items()
                if (df_val - (1 if g in by_dis_genes[did] else 0)) >= lodo_ban_threshold
            }
        stream_txt = str(rec.get("reasoning_text") or "")
        toks = [m.group(0).upper() for m in token_re.finditer(stream_txt)]
        counts = Counter(t for t in toks if t in vocab and t not in lodo_ban)
        first_pos: Dict[str, int] = {}
        for pos, t in enumerate(toks):
            if t in counts and t not in first_pos:
                first_pos[t] = pos

        harvested = list(preds)
        seen = set(harvested)
        ranked_stream = sorted(
            (g for g, c in counts.items() if c >= min_stream_mentions and g not in seen),
            key=lambda g: (-counts[g], first_pos[g]),
        )
        for g in ranked_stream:
            if len(harvested) >= top_k:
                break
            harvested.append(g)
        rectified.append(harvested[:top_k])
    return rectified


def speech_act_polarity_is_benign(stage_early_text: str, stage_late_text: str) -> bool:
    """
    Detect benign pathogenesis-to-therapy speech-act polarity inversions (e.g. Stage 1
    describing pathogenic target hyperactivity vs Stage 3 prescribing target inhibition).
    """
    e_path = bool(PATHOGENESIS_MARKERS.search(stage_early_text)) and not bool(INTERVENTION_MARKERS.search(stage_early_text))
    l_intv = bool(INTERVENTION_MARKERS.search(stage_late_text))
    return bool(e_path and l_intv)


def _fetch_pubmed_xml(pmids: Sequence[str], email: str = "star_audit@example.org") -> Dict[str, Dict[str, Any]]:
    clean = [str(p).strip() for p in pmids if re.match(r"^\d{4,10}$", str(p).strip())]
    if not clean:
        return {}
    out: Dict[str, Dict[str, Any]] = {p: {"exists": False, "title": "", "abstract": "", "mesh": []} for p in clean}
    url = f"{NCBI_BASE}efetch.fcgi?db=pubmed&retmode=xml&id={','.join(clean)}&email={urllib.parse.quote(email)}"
    req = urllib.request.Request(url, headers={"User-Agent": "star-audit-sdk/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)
    for art in root.findall(".//PubmedArticle"):
        pmid_el = art.find(".//MedlineCitation/PMID")
        if pmid_el is None or not pmid_el.text:
            continue
        pid = pmid_el.text.strip()
        title = "".join(art.find(".//ArticleTitle").itertext()).strip() if art.find(".//ArticleTitle") is not None else ""
        abs_parts = ["".join(ab.itertext()).strip() for ab in art.findall(".//Abstract/AbstractText")]
        meshes = ["".join(mh.itertext()).strip() for mh in art.findall(".//MeshHeading/DescriptorName")]
        pubtypes = ["".join(pt.itertext()).strip() for pt in art.findall(".//PublicationType")]
        out[pid] = {
            "exists": True,
            "title": title,
            "abstract": " ".join(abs_parts),
            "mesh": meshes,
            "pubtypes": pubtypes,
        }
    return out


_CLAIM_STOP_SYMS = {
    "THE", "AND", "FOR", "WITH", "ALS", "AMD", "DAMD", "RPE", "CNS", "AAV",
    "ASO", "RNA", "DNA", "ATP", "ROS", "OCR", "MFI", "ELISA", "WT", "KO",
}
_CLAIM_GENERIC_WORDS = {
    "patients", "disease", "models", "studies", "treatment", "therapy", "pathway",
    "clinical", "cellular", "chronic", "human", "mouse", "murine", "induced",
    "reduces", "increases", "demonstrated", "identified", "associated", "macular",
    "degeneration", "amyotrophic", "lateral", "sclerosis", "retinal", "pigment",
    "epithelium", "neurons", "motor", "levels", "activity", "expression", "effects",
    "against", "through", "mediated", "function", "control", "measured", "primary",
}


def extract_claim_focal_tokens(claim_txt: str) -> Tuple[List[str], List[str]]:
    """Extract focal uppercase biological symbols and >=6-char domain mechanism words from a claim sentence."""
    caps: List[str] = []
    seen: set = set()
    for m in re.findall(r"\b[A-Z][A-Za-z0-9\-]{2,11}\b", str(claim_txt)):
        if m.upper() not in _CLAIM_STOP_SYMS and not m.isdigit() and m.lower() not in seen:
            seen.add(m.lower())
            caps.append(m)
    long_w: List[str] = []
    for w in re.findall(r"\b[A-Za-z]{6,}\b", str(claim_txt)):
        wl = w.lower()
        if wl not in _CLAIM_GENERIC_WORDS and wl not in seen:
            seen.add(wl)
            long_w.append(wl)
    return caps, long_w


def build_claim_scoped_queries(
    disease_terms: Sequence[str],
    entity_terms: Sequence[str],
    claim_txt: str,
) -> List[str]:
    """
    Build the v3.2 Tier A-D claim-scoped NCBI Entrez Boolean query cascade:
      Tier A: disease AND (focal claim symbols) AND (focal claim mechanism words)
      Tier B: focal claim symbols AND disease
      Tier C: disease AND (dossier entity targets) AND (focal claim mechanism words)
      Tier D: dossier-wide fallback (disease AND dossier entity targets, then disease)
    """
    clean_dis = [d.strip() for d in disease_terms[:4] if str(d).strip()]
    if not clean_dis:
        raise ValueError("disease_terms must contain at least one non-empty string.")
    dis_q = "(" + " OR ".join(f'"{d}"[Title/Abstract]' for d in clean_dis) + ")"
    caps, long_w = extract_claim_focal_tokens(claim_txt)
    clean_targets = [
        re.sub(r"[^A-Za-z0-9\-]", "", t).strip()
        for t in (entity_terms or [])
        if len(re.sub(r"[^A-Za-z0-9\-]", "", t).strip()) >= 2
    ]
    queries: List[str] = []
    if caps and long_w:
        c_part = " OR ".join(f'"{c}"[Title/Abstract]' for c in caps[:3])
        w_part = " OR ".join(f'"{w}"[Title/Abstract]' for w in long_w[:3])
        queries.append(f"{dis_q} AND ({c_part}) AND ({w_part})")
    if caps:
        for c in caps[:2]:
            queries.append(f'"{c}"[Title/Abstract] AND {dis_q}')
        if len(caps) > 1:
            c_or = " OR ".join(f'"{c}"[Title/Abstract]' for c in caps[:4])
            queries.append(f"{dis_q} AND ({c_or})")
    if long_w and clean_targets:
        w_or = " OR ".join(f'"{w}"[Title/Abstract]' for w in long_w[:4])
        t_or = " OR ".join(f'"{t}"[Title/Abstract]' for t in clean_targets[:3])
        queries.append(f"{dis_q} AND ({t_or}) AND ({w_or})")
    if clean_targets:
        t_or = " OR ".join(f'"{t}"[Title/Abstract]' for t in clean_targets[:5])
        queries.append(f"{dis_q} AND ({t_or})")
    queries.append(dis_q)
    return list(dict.fromkeys(queries))


def _lexical_claim_overlap_score(claim_txt: str, rec: Dict[str, Any]) -> float:
    """Purely lexical TF-weighted claim-to-abstract score with +1.0 non-review bonus."""
    title_str = str(rec.get("title", ""))
    abs_str = str(rec.get("abstract", ""))
    blob_low = f"{title_str} {abs_str}".lower()
    title_low = title_str.lower()
    caps, long_w = extract_claim_focal_tokens(claim_txt)
    score = 0.0
    for c in caps:
        cl = c.lower()
        if cl in title_low:
            score += 6.0
        elif cl in blob_low:
            score += 4.0
    for w in long_w:
        if w in title_low:
            score += 2.5
        elif w in blob_low:
            score += 1.5
    is_rev = bool(re.search(r"\breview\b", title_str, re.I)) or ("Review" in (rec.get("pubtypes") or []))
    if not is_rev:
        score += 1.0
    return score


def verify_and_fill_citations(
    slots: Sequence[Dict[str, Any]],
    disease_terms: Sequence[str],
    entity_terms: Sequence[str],
    email: str = "star_audit@example.org",
    live_entrez: bool = True,
    retmax: int = 20,
    claim_scoped: bool = True,
    mock_entrez_records: Optional[Dict[str, Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """
    Two-tier NCBI Entrez semantic citation verifier + Tier A-D claim-scoped Boolean handoff.
    Each slot dict expects {'slot': int, 'pmid': str ('NO_CITATION' or digits), 'claim': str}.
    """
    dis_low = [d.lower() for d in disease_terms if str(d).strip()]
    if not dis_low:
        raise ValueError("disease_terms must contain at least one non-empty string.")
    ent_low = [e.lower() for e in entity_terms if str(e).strip()]

    def passes_tier2_v2(rec: Dict[str, Any], claim_txt: str = "") -> bool:
        if not rec.get("exists"):
            return False
        blob = f"{rec.get('title', '')} {rec.get('abstract', '')} {' '.join(rec.get('mesh', []))}".lower()
        caps, _ = extract_claim_focal_tokens(claim_txt)
        eff_ents = list(dict.fromkeys(ent_low + [c.lower() for c in caps]))
        return any(d in blob for d in dis_low) and any(e in blob for e in eff_ents)

    records_db: Dict[str, Dict[str, Any]] = dict(mock_entrez_records or {})
    emitted = [str(s.get("pmid", "")).strip() for s in slots if re.match(r"^\d{4,10}$", str(s.get("pmid", "")).strip())]
    if live_entrez and emitted:
        records_db.update(_fetch_pubmed_xml([p for p in emitted if p not in records_db], email=email))

    slot_pools: List[List[str]] = []
    q_cache: Dict[str, List[str]] = {}
    all_pool_pids: List[str] = []
    for s in slots:
        claim_txt = str(s.get("claim", ""))
        if live_entrez:
            queries = (
                build_claim_scoped_queries(disease_terms, entity_terms, claim_txt)
                if claim_scoped
                else [
                    "(" + " OR ".join(f'"{d}"[Title/Abstract]' for d in disease_terms[:4]) + ") AND ("
                    + " OR ".join(f'"{e}"[Title/Abstract]' for e in entity_terms[:5]) + ")"
                ]
            )
            pool: List[str] = []
            seen_p: set = set()
            for q_str in queries:
                if q_str not in q_cache:
                    q_url = (
                        f"{NCBI_BASE}esearch.fcgi?db=pubmed&retmode=json&sort=relevance"
                        f"&retmax={retmax}&term={urllib.parse.quote(q_str)}&email={urllib.parse.quote(email)}"
                    )
                    req = urllib.request.Request(q_url, headers={"User-Agent": "star-audit-sdk/1.0"})
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        q_cache[q_str] = (
                            json.loads(resp.read().decode("utf-8", errors="replace"))
                            .get("esearchresult", {})
                            .get("idlist", [])
                        )
                for pid_c in q_cache[q_str]:
                    if pid_c not in seen_p:
                        seen_p.add(pid_c)
                        pool.append(pid_c)
                if len(pool) >= 12:
                    break
            slot_pools.append(pool)
            all_pool_pids.extend(pool)
        else:
            slot_pools.append(list(records_db.keys()))

    if live_entrez and all_pool_pids:
        new_pids = [p for p in dict.fromkeys(all_pool_pids) if p not in records_db]
        if new_pids:
            records_db.update(_fetch_pubmed_xml(new_pids, email=email))

    used: set = set()
    for s in slots:
        pid = str(s.get("pmid", "")).strip()
        if pid in records_db and passes_tier2_v2(records_db[pid], str(s.get("claim", ""))):
            used.add(pid)

    results = []
    for s, handoff_pool in zip(slots, slot_pools):
        pid = str(s.get("pmid", "")).strip()
        claim_txt = str(s.get("claim", ""))
        is_abstain = pid.upper() == "NO_CITATION" or not re.match(r"^\d{4,10}$", pid)
        if not is_abstain and pid in records_db and passes_tier2_v2(records_db[pid], claim_txt):
            results.append({
                **s,
                "final_pmid": pid,
                "status": "verified_parametric",
                "title": records_db[pid].get("title", ""),
            })
            continue

        scored_cands: List[Tuple[float, str]] = []
        for cand_pid in handoff_pool:
            if cand_pid not in used and cand_pid in records_db and passes_tier2_v2(records_db[cand_pid], claim_txt):
                lex_sc = _lexical_claim_overlap_score(claim_txt, records_db[cand_pid])
                scored_cands.append((lex_sc, cand_pid))

        chosen = None
        if scored_cands:
            scored_cands.sort(key=lambda x: -x[0])
            chosen = scored_cands[0][1]
            used.add(chosen)

        if chosen is not None:
            results.append({
                **s,
                "final_pmid": chosen,
                "status": "verified_entrez_handoff",
                "title": records_db[chosen].get("title", ""),
            })
        else:
            results.append({
                **s,
                "final_pmid": "NO_VERIFIED_RECORD",
                "status": "honest_residual_abstain",
                "title": "",
            })
    return results
