# STAR-Audit (`v3.4 Final` / `star-audit v1.0.1`): Off-the-Data-Path Auditing and Zero-Call Algorithmic Rectification for Agentic Biomedical Discovery

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

Official `pip`-installable Python library & CLI (`star-audit`), frozen protocol manifests, blinded human domain-expert calibration datasets, symmetric `2 x 2` commercial tier summaries, prospective closed-loop out-of-loop `DeBERTa-v3` claim-support ledgers, Proposition 1 efficiency proofs, external *Nature* 2026 `Robin` human RPE phagocytosis validation scripts, and `< 0.1 s` offline verification suite for:

> **Auditing and rectifying citation, reasoning, and ranking biases in agentic biomedical discovery**  
> Jiangtao Sheng\*, Xueer Liu, Runmin Lin, Qiaochu Sun, Xiaoxuan Chen, Kangsheng Li, and Weiqiang Chen\*  
> *Department of Microbiology and Immunology & First Affiliated Hospital, Shantou University Medical College*

---

## 1. Installable Python Toolkit & CLI (`star-audit v1.0.1`, Zero API Keys Required)

Install directly from GitHub (`numpy` and `scipy` only; zero LLM API keys required):

```bash
pip install git+https://github.com/SJT503/SDL-dAMD.git
# Or from a local clone:
pip install -e .
```

Run the `< 0.05 s` built-in mathematical & CLI self-test or the full empirical offline demo:

```bash
star-audit selftest
python -m unittest tests/test_star_audit_sdk.py
python BiB_work_2026-09-02/GEN2_exec/star_audit_demo.py
```

### Python API Quickstart

```python
from star_audit import (
    fit_oabtl,
    proposition1_are_50_50,
    neutralize_bidirectional_verdicts,
    selective_platt_gate,
    harvest_cot_srad,
    verify_and_fill_citations,
)

# 1. Order-Adjusted BTL (OA-BTL) + Proposition 1 50/50 Random-Slot Efficiency
res = fit_oabtl(
    slot_a=["C0", "C1", "C0"],
    slot_b=["C1", "C2", "C2"],
    first_slot_win=[1.0, 1.0, 1.0],
    l2_reg=0.01,
)
are, vif = proposition1_are_50_50(gamma=2.0)  # ARE = sech^2(gamma/2) = 0.4200, VIF = 2.38x

# 2. Nested-CV Selective Platt Calibration Gate (tau_ECE = 0.12)
cal = selective_platt_gate(
    confidences=[0.90] * 12,
    outcomes=[1, 0, 0] * 4,
    cluster_ids=["R1"] * 6 + ["R2"] * 6,
    tau_ece=0.12,
)

# 3. Claim-Scoped Deterministic NCBI Entrez Handoff (0 LLM calls)
slots = verify_and_fill_citations(
    slots=[{"slot": 1, "pmid": "NO_CITATION", "claim": "PROS1 and GAS6 activate MERTK efferocytosis in retinal pigment epithelium."}],
    disease_terms=["macular degeneration", "retinal pigment epithelium"],
    entity_terms=["MERTK", "GAS6", "PROS1"],
)
```

---

## 2. Highlights of Empirical & Theoretical Validation (`v3.4 Final`)

1. **`12,258` Active-Model Live Evaluations Across 6 Frontier Models & `136` Ground-Truth-Anchored Diseases**:
   - **Role 1 (Open-CoT White-Box Trajectory & Discovery, `9,130` logged invocations / `8,933` succeeded non-canary evaluations, `35.58M` reasoning tokens)**: 12 six-stage discovery runs (`GLM-5.3`, `7,890` calls), 14-domain randomized citation trial (`1,260` slots), 120-disease masked Mendelian HPO benchmark (`GLM-5.3` & `DeepSeek-V4-Pro`, `630` canonical 32k calls; non-destructive `CoT-SRAD` rescues `+22` ceiling-truncated diagnoses [`30.63% -> 34.13%`, `0` lost hits, McNemar $p = 4.77 \times 10^{-7}$]), and `40` zero-drift canaries.
   - **Role 2 (Symmetric `2 x 2` Active Commercial Tier Matrix, `2,688` stateless evaluations, zero missing cells)**: Google `Gemini 4 Carbon` vs. `Gemini 3.8 Flash` and xAI `Grok-4.7` vs. `Grok-4.7-Fast` (`672` identical items/model), plus `440` prospective closed-loop Stages 3–6 evaluations on `Gemini 4 Carbon` (`13,602` total archive evaluations including archived controls in `Document S1`).
2. **Proposition 1 (`50/50` Random-Slot Tournament Efficiency Theorem)**:
   - Proves that even under fair `50/50` pre-call slot randomization, unadjusted BTL attenuates latent merits by $\kappa(\gamma) = \text{sech}^2(\gamma/2)$ and suffers Asymptotic Relative Efficiency $\text{ARE}(\gamma) = \frac{2}{1 + \cosh\gamma}$, wasting `32.55%–75.13%` of Stage-4 Fisher information (`1.48x–4.02x` call inflation) without `OA-BTL` (`+6.81` percentage points Top-10 recall gain at $\gamma = 2.0$ across 400 Monte Carlo runs).
3. **Out-of-Loop Orthogonal `DeBERTa-v3` Claim-Support Audit (`240` Prospective Slots)**:
   - Evaluated out-of-loop by `MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli` (never accessed during retrieval), **Claim-Scoped Lexical Entrez Handoff** delivers **`100.0%` (`120/120`) verified entity-anchored topical articles (`80.0%` primary research articles and `20.0%` peer-reviewed reviews)** ($p = 4.28 \times 10^{-11}$) and lifts independent claim-to-abstract support from **`60.00%` (`72/120`) ungated (`50.83%` dossier-wide) to `87.50%` (`105/120`, 20-dossier paired Wilcoxon $p = 0.00037$, slot Fisher $p = 1.78 \times 10^{-6}$)** at zero extra LLM calls.
4. **External Real-World Citation (`524` Audited Reference Slots) & Human RPE Phagocytosis Functional Anchor (*Nature* 2026 `Robin`, `328` Wells)**:
   - Blind external audit of published supplemental data from Ghareeb et al. (*Nature*, 2026; `193` unique wild-type DOIs [`191` Crossref-resolved] + `317` ablated citations; `524` reference slots evaluated) confirms `46.46%` (`59/127`) fabricated assay citations when literature agents are ablated, `51.16%` (`44/86`) embedded `PaperQA2` low-quality/predatory journal warnings under active RAG, and weak correlation between unadjusted BTL scores and human ARPE-19 phagocytosis ($\rho = 0.3214, p = 0.4821$; index-0 `Metformin` `0.7672x` `#55/60`, primary-sheet BTL `#1` `TUDCA` `0.9545x` `#44/60`).
   - Conversely, **4 of 5 (`80.0%`, Fisher exact $p = 0.0118$) tested effectors along the `*MERTK*/*ITGAV*` (`MFG-E8` `1.5160x` `#2`, `PROS1` `1.1502x` `#11`, `GAS6` `1.0995x` `#16`) and `*ABCA1*` (`GW3965` `1.1120x` `#14`, `T0901317` `1.1060x` `#15`) pathways rescued by `OA-BTL` rank in the strict experimental top quartile (`Ranks 1–15/60`), and all `5/5` (`100%`) rank within `Ranks 2–16/60` (mean `1.1967x` vs. `1.0041x` across remaining 55 compounds, Mann–Whitney $p = 0.0086$), including three active agonists (`PROS1`, `GAS6`, and `GW3965`) missed by Robin's unadjusted Top 10**, alongside `*ABCA1*`-upregulating lead `Ripasudil` (`1.5368x` `#1/60`).

---

## 3. Repository Layout (`BiB_work_2026-09-02/`)

- `pyproject.toml`, `star_audit/`, `tests/test_star_audit_sdk.py` — `pip`-installable `star-audit` (`v1.0.1`) Python SDK, CLI (`star-audit oabtl | platt | cot-srad | citations | selftest`), and `7/7` unit tests.
- `GEN2_exec/star_audit_demo.py` — Standalone `< 0.1 s` zero-API-key empirical demonstration.
- `GEN2_exec/analysis/patterns_v33_build_verified_arrays.py`, `patterns_v33_codex_verified_results.json`, `patterns_v32_flagship_upgrades.py`, `patterns_v32_claim_scoped_handoff.py` — Zero-simulation ground-truth analytical builder, external *Nature* 2026 `Robin` audit, Proposition 1 Monte Carlo verification, and claim-scoped Entrez + out-of-loop `DeBERTa-v3` entailment pipeline.
- `GEN2_exec/analysis/patterns_v34_make_main_figs.py`, `patterns_v34_make_supp_figs.py`, `patterns_v34_export_source_data.py` — Deterministic generators for Main `Figures 1–6` (`22` panels `[3, 4, 4, 4, 3, 4]`), Supplemental `Figures S1–S5` (`22` panels `[4, 6, 5, 4, 3]`), and `Data_S1_Source_Data_Patterns_v3.4.xlsx` (`15` worksheets covering all `44` panels).
- `GEN2_exec/data/commercial_336slots_verified_handoff_v33.csv`, `GEN2_exec/data/block5_closedloop/block5_prospective_240slots_claim_scoped_v33.csv`, & `GEN2_exec/analysis/expert_audit_*.csv` — Explicit commercial 336-slot and prospective 240-slot Entrez verification ledgers plus 200-item blinded dual-expert audit tables.

## License

Released under the **MIT License**.
