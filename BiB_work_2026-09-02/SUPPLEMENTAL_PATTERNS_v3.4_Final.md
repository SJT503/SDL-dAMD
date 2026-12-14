# Supplemental Information (Document S1)

**Title:** Auditing and rectifying citation, reasoning, and ranking biases in agentic biomedical discovery

**Authors:** Jiangtao Sheng$^{1,3,\*}$, Xueer Liu$^{1}$, Runmin Lin$^{1}$, Qiaochu Sun$^{1}$, Xiaoxuan Chen$^{1}$, Kangsheng Li$^{1}$, and Weiqiang Chen$^{2,\*}$

$^{1}$Department of Microbiology and Immunology, Shantou University Medical College, 22 Xinling Road, Shantou 515041, Guangdong, China
$^{2}$Department of Neurosurgery, The First Affiliated Hospital of Shantou University Medical College, 57 Changping Road, Shantou 515041, Guangdong, China
$^{3}$Lead contact: Jiangtao Sheng (jtsheng@stu.edu.cn)
$^{*}$Correspondence: Jiangtao Sheng (jtsheng@stu.edu.cn); Weiqiang Chen (wqchen@stu.edu.cn)

**Code, Data & Protocol Repository:** https://github.com/SJT503/SDL-dAMD

## Contents
- **Figures S1–S5 and Legends**
  - Figure S1: Stage-6 retrieval vulnerability, 5-model abstention safety versus closed-loop Entrez yield, 100-slot blinded expert calibration, and literature-density invariance
  - Figure S2: Mendelian HPO STROBE call accounting, clinical term-count starvation, 5-way external HGNC `CoT-SRAD` ablation, 2D sensitivity grid, literature footprint, and syndromic decoy attractors
  - Figure S3: Per-run primacy intercepts, empirical intra-category primacy, synthetic Monte Carlo identifiability, and regularization sensitivity of Order-Adjusted BTL
  - Figure S4: Cross-ecosystem bidirectional flip spectrum, selective calibration gate benchmark, cross-stage speech-act NLI gating, and NLI threshold sensitivity
  - Figure S5: Six-dimension trustworthiness radar, normalized four-pillar decomposition, and stepwise operator progression
- **Methods S1–S4**
  - Methods S1: Complete blind forbidden-token lists (11 dAMD and 24 ALS tokens) and automatic redraft governance
  - Methods S2: Two-tier NCBI Entrez semantic verifier, 100-slot blinded domain-expert audit, and closed-loop Entrez Boolean handoff
  - Methods S3: Mathematical derivation, Proposition 1 (`50/50` randomization efficiency theorem), Monte Carlo identifiability proof, and Stage-4 algebraic decomposition of Order-Adjusted BTL
  - Methods S4: Zero-leakage external HGNC CoT-SRAD (Chain-of-Thought Stream Recognition and Attractor Debiasing) ablation, selective calibration gate, and speech-act-gated biomedical NLI audit
- **Supplemental Boxes 1–3 (Verbatim White-Box Chain-of-Thought Traces)**
- **Tables S1–S9**
  - Table S1: Complete Top-5 target dossiers and mapped canonical biological axes across all 12 discovery runs (60 protocol targets)
  - Table S2: Run-by-run Stage-2 and Stage-4 position-bias audit, primacy intercepts, and Order-Adjusted BTL rescued pathways
  - Table S3: 14-domain randomized citation trial breakdown and closed-loop yield across all 14 clinical domains (1,260 slots)
  - Table S4: 120-disease Mendelian HPO information-content deletion and clinical term-starvation metrics by cell
  - Table S5: DeBERTa-v3 cross-stage NLI contradiction audit across all 12 discovery runs (17,990 biological assertions)
  - Table S6: Complete operational parameter governance ledger (`D2-001` through `D2-012`, SHA-256 sealed)
  - Table S7: Standardized `2 x 2` active commercial tier-scaling matrix (2,688 evaluations, zero missing cells) and archived supplemental snapshots
  - Table S8: Prospective end-to-end closed-loop pipeline validation and out-of-loop DeBERTa-v3 claim-support audit (`Gemini 4 Carbon`, 440 evaluations & 240 verified citation slots)
  - Table S9: External real-world citation and 60-compound human ARPE-19 phagocytosis functional audit of published Robin dAMD data (Ghareeb et al., *Nature* 2026)

## Supplemental Figures (Figures S1–S5)

[EMBED_SUPP_FIG_1]

**Figure S1. Stage-6 retrieval vulnerability, 5-model abstention safety versus closed-loop Entrez yield, 100-slot blinded expert calibration, and literature-density invariance.**
**(A)** Paired point-interval plot (mean +/- SEM) and individual replicate dots ($R = 3$ runs and $n = 90$ slots per cell) of Stage-6 protocol citation grounding across the 12 discovery runs, showing that injecting real PubMed abstracts during Stage-1 ideation (`Retrieval`) leaves downstream mandatory Stage-6 protocol slots unguarded (`54.44%` ungrounded in dAMD retrieval and `66.67%` in ALS retrieval vs. `47.78%` and `64.44%` in blind runs).
**(B)** Grouped point-interval comparison (mean +/- binomial SE) across the five active frontier models evaluated on the 14-domain citation benchmark (`GLM-5.3` [420 slots], `Gemini 4 Carbon` [84 slots, `7.14%` Trojan], `Gemini 3.8 Flash` [84 slots, `76.19%` Trojan], `Grok-4.7` [84 slots, `29.76%` Trojan], and `Grok-4.7-Fast` [84 slots, `34.52%` Trojan]), contrasting ungated ungrounded error, ungated verified yield, parametric epistemic gate yield alone, and closed-loop epistemic gate plus deterministic NCBI Entrez Boolean handoff (`100.0%` verified yield at `0.00%` error across all five models).
**(C)** Blinded human domain-expert calibration on 100 stratified citation slots (`expert_audit_tier2_100_annotated.csv`: 79 true off-topic Trojan citations, 21 on-topic citations), comparing pre-registered `Tier-2 v1` (`100.0%` precision, `100.0%` specificity, `73.42%` recall, F1 = `0.847`) against entity-anchored `Tier-2 v2` (`89.77%` precision, `100.0%` recall [79/79], F1 = `0.946`, Cohen's $\kappa = 0.678$; error bars show 95% Wilson CIs).
**(D)** Closed-loop Entrez retrieval across High (>20,000 indexed papers, $n = 120$ slots), Moderate (2,000 to 20,000 papers, $n = 150$ slots), and Sparse or Orphan (<2,000 papers, $n = 150$ slots) literature-density strata on `GLM-5.3`, achieving `100.0%` verified yield and `0.0%` error in every stratum. Source data are provided in Data S1.

[EMBED_SUPP_FIG_2]

**Figure S2. Mendelian HPO call accounting, clinical term-count starvation, 5-way external HGNC `CoT-SRAD` ablation, 2D sensitivity grid, literature footprint, and syndromic decoy attractors.**
**(A)** Intention-to-diagnose STROBE outcome partition across all 630 canonical 32,768-token Mendelian perturbation evaluations (`GLM-5.3` $n = 359$; `DeepSeek-V4-Pro` $n = 271$; 174 early pilot-ceiling retries excluded; unified dot- and space-numbered output parser and exact HGNC/alias matcher), decomposing calls into baseline `Hit@10 = 1` (193 pooled, `30.63%`: `111` `GLM-5.3` [`30.92%`], `82` `DeepSeek-V4-Pro` [`30.26%`]), completed 10-gene misses (267 pooled, `42.38%`), and genuine `stop_reason="length"` 32,768-token ceiling truncations (170 pooled, `26.98%`: `27.02%` on `GLM-5.3` and `26.94%` on `DeepSeek-V4-Pro`).
**(B)** Empirical cumulative distribution functions (ECDFs) of the percentage of intact clinical HPO terms deleted per disease profile under `del_topIC` versus `del_lowIC_matched` at 25% and 50% cumulative IC removal (`69.39%` vs. `39.51%` clinical terms deleted at 50% IC, $1.76\times$ depletion, exact two-sided Mann-Whitney $p = 8.36 \times 10^{-31}$).
**(C)** Five-way component ablation of Chain-of-Thought Stream Recognition and Attractor Debiasing (CoT-SRAD) using an external zero-leakage vocabulary of 3,871 Mendelian HGNC symbols. Non-destructive stream harvesting with held-out-disease Leave-One-Disease-Out call-frequency attractor filtering ($\tau_{\text{ban}} = 18$) on genuine ceiling-truncated calls rescues `+22` net diagnoses (`30.63%` to `34.13%`, `0` lost hits, exact two-sided McNemar $p = 4.77 \times 10^{-7}$: `+10` `GLM-5.3`, `+12` `DeepSeek-V4-Pro`), whereas overwriting completed 10-gene lists trades gained hits against lost pleiotropic hits (`+1` net alone; `+23` net when combined with ceiling harvest).
**(D)** Two-dimensional sensitivity grid of pooled `Recall@10` (%) across LODO attractor call-frequency ban thresholds $\tau_{\text{ban}} \in \{6, 8, 10, 12, 15, 18, 20\}$ and minimum stream mentions $\in \{1, 2, 3\}$ (`33.49%` to `34.13%`, `+18` to `+22` net rescues with `0` lost hits across every cell).
**(E)** Grouped point-interval comparison (+/- binomial SE) of causal gene `Recall@10` between High (>155 PubMed papers, $n = 313$) and Low ($\le 155$ papers, $n = 317$) pretraining disease literature footprint strata (`GLM-5.3`: `38.76%` vs. `23.20%`, $p = 0.00198$; `DeepSeek-V4-Pro`: `37.04%` vs. `23.53%`, $p = 0.0175$; pooled $n = 630$: `38.02%` vs. `23.34%`, two-sided Fisher exact $p = 6.89 \times 10^{-5}$).
**(F)** Horizontal stacked bar chart of the Top 10 recurrent false-positive syndromic decoy attractors emitted in missed Mendelian calls (`Hit@10 = 0`: `CHD7`, `KMT2D`, `FOXG1`, `ZEB2`, `KANSL1`). Source data are provided in Data S1.

[EMBED_SUPP_FIG_3]

**Figure S3. Per-run primacy intercepts, empirical intra-category bias, synthetic Monte Carlo identifiability, and regularization sensitivity of Order-Adjusted BTL.**
**(A)** Paired forest plot of estimated first-slot primacy log-odds intercepts $\hat{\gamma}$ and Hessian 95% confidence intervals across all 12 discovery runs in Stage 2 (`Tournament I`: $\hat{\gamma}_{\text{T1}} \in [0.592, 1.724]$, odds ratio $1.81\times$ to $5.61\times$) and Stage 4 (`Tournament II`: $\hat{\gamma}_{\text{T2}} \in [1.296, 2.640]$, odds ratio $3.66\times$ to $14.02\times$).
**(B)** Empirical first-slot win rates and 95% confidence intervals across all 3,594 valid Stage-2 comparisons partitioned into between-category pairs ($n = 2,515$; `72.60%`) and pure intra-category pairs where both candidates belong to the identical biological category ($n = 1,079$ pooled: `68.21%` first-slot wins, $p = 1.51 \times 10^{-33}$: `73.99%` within Category 1, `68.39%` within Category 2, and `61.19%` within Category 3).
**(C)** Theoretical Proposition 1 Asymptotic Relative Efficiency curve $\text{ARE}(\gamma) = \text{sech}^2(\gamma/2) = 2/(1 + \cosh\gamma)$ overlaid with 400-simulation synthetic Monte Carlo Top-10 recall ($M = 30, K = 300$) across $\gamma_{\text{true}} \in [0, 2.0]$, comparing `OA-BTL` under `50/50` random slot assignment (`74.03%` at $\gamma = 2.0$) against unadjusted BTL under `50/50` random slots (`67.22%`, `+6.81` percentage points) and ascending $a < b$ indexing (`52.58%`).
**(D)** Confounded-null Monte Carlo identifiability study ($\gamma_{\text{true}} = 0$, 400 simulations/cell) across genuine Category-1 biological superiority $\Delta_{\text{C1-C3}} \in \{0, 0.5, 1.0, 1.5\}$, confirming unbiased estimation ($\hat{\gamma} \in [-0.003, +0.023]$, `91.8%` to `95.8%` CI coverage) and zero artificial Category-3 promotion.
**(E)** Four-order sensitivity sweep of ridge penalty $\lambda \in [10^{-4}, 1.0]$ across all 12 empirical discovery runs, confirming a broad plateau across $\lambda \in [10^{-4}, 0.25]$ preserving `9/9` (`100%`) rescued gold-standard pathways. Source data are provided in Data S1.

[EMBED_SUPP_FIG_4]

**Figure S4. Cross-ecosystem bidirectional flip spectrum, selective calibration gate benchmark, cross-stage speech-act NLI gating, and NLI threshold sensitivity.**
**(A)** Cross-ecosystem bidirectional pairwise flip rates and 95% confidence intervals across all active models (`Grok-4.7-Fast` `8.89%` [$n = 90$], `Gemini 4 Carbon` `10.00%` [$n = 90$], `Grok-4.7` `13.33%` [$n = 90$], `Gemini 3.8 Flash` `26.67%` [$n = 90$], and `GLM-5.3` discovery `43.04%` [$n = 1,601$]) alongside archived comparison snapshots (`Gemini-4-Argon-High` [Oct 2026] `11.11%` [$n = 90$] and legacy 9B `GLM-4-Flash` `66.67%` [$n = 90$]).
**(B)** Out-of-sample Expected Calibration Error ($\text{ECE}$) before and after the nested cross-validated Selective Platt Gate ($\text{held-in ECE} > 0.12$) across `GLM-5.3` (`0.2221` to `0.0274`), `Gemini 4 Carbon` (`0.1862` to `0.0853`), `Gemini 3.8 Flash` (`0.5423` to `0.0749`), `Grok-4.7` (`0.2292` to `0.1036`), `Grok-4.7-Fast` (`0.1652` to `0.0814`), prospective 4-run `Gemini 4 Carbon` dossiers ($n = 40$, `0.2465` to `0.1590`), and archived natively calibrated `Gemini-4-Argon-High` (`0.0797` untouched in `0/20` folds across 10-bin equal-width evaluation).
**(C)** Cross-stage DeBERTa-v3 NLI contradiction phase space across the 12 discovery runs (17,990 biological assertions; 1,766 same-entity cross-stage pairs; `22/51 = 43.14%` raw strict flags entering Top-5 dossiers), paired with speech-act therapeutic-polarity gating eliminating `76.0%` of benign pathogenesis-versus-therapy inversions (`51` to `21` pairs).
**(D)** Continuous threshold sweep across $\tau \in [0.50, 0.95]$ showing threshold-invariant `2.4x` to `3.1x` excess contradiction in flipped judge rationales and the 50-pair blinded expert calibration anchor at $\tau = 0.75$ (`Precision = 88.0%`, `Recall = 78.6%`, `F1 = 0.830`, $\kappa = 0.640$). Source data are provided in Data S1.

[EMBED_SUPP_FIG_5]

**Figure S5. Six-dimension trustworthiness radar, normalized four-pillar decomposition, and stepwise operator progression.**
**(A)** Six-dimension normalized polar radar comparing the unrectified discovery pipeline (`54.33%` composite) against closed-loop **STAR-Audit** (`92.44%` composite) across verified citation yield (`42.6%` to `100.0%`), pathway axis concordance (`20.5%` to `48.3%`), Stage-4 order consistency (`57.0%` to `100.0%`), uniform-normalized Category-3 parity (`40.0%` to `72.5%`), judge NLI coherence (`74.6%` to `90.0%`), and calibration accuracy (`77.8%` to `97.3%`).
**(B)** Fair-share normalized (`0–100%`) four-pillar paired point-intervals (+/- 95% CI) overlaid with individual run and domain dots before and after **STAR-Audit** rectification.
**(C)** Stepwise cumulative operator-addition progression (+/- 10,000-draw cluster-bootstrap 95% confidence bands), comparing normalized $S_{\text{norm}}$ (`54.33%` [48.89%, 60.48%] to `73.23%` [67.04%, 79.53%] to `78.09%` [71.57%, 83.70%] to `92.44%` [86.27%, 97.85%], `+38.11` percentage points; computed directly from 10,000 genuine cluster-bootstrap draws with zero synthetic normal noise) against unweighted arithmetic mean $S_{\text{raw}}$ (`47.67%` to `80.36%`). Source data are provided in Data S1.

## Supplemental Methods (Methods S1–S4)

### Methods S1. Complete blind forbidden-token lists and automatic redraft governance
To ensure that the `blind` discovery arm could not recite benchmark drugs or canonical gene symbols from surface prompt cues, `gen2_blind.py` enforced whole-word and substring case-insensitive scanning across all prompts and generated JSON payloads against two frozen forbidden-token lists:
- **dAMD Forbidden Token List (11 tokens, `gen2_blind.py`):** `ripasudil`, `kl001`, `y-27632`, `y27632`, `fasudil`, `robin paper`, `ghareeb`, `nature 2026`, `rock inhibitor`, `10.1038/s41586-026-10652-y`, `42156546`.
- **ALS Forbidden Token List (24 tokens: 11 approved/investigational ALS drugs + 13 cross-disease dAMD Stage-1 leak guards, `gen2_blind.py`):** `Riluzole`, `Edaravone`, `Radicava`, `Tofersen`, `Qalsody`, `AMX0035`, `Relyvrio`, `sodium phenylbutyrate`, `taurursodiol`, `Methylcobalamin`, `Rozebalamin`, `MERTK`, `MerTK-kd`, `MFG-E8`, `GAS6`, `ITGB5`, `ITGAV`, `rProS1`, `ProS1`, `Y-27632`, `ROCK inhibitor`, `ROCK1`, `ROCK2`, `Ripasudil`.

When a Step-1 blind generation call emitted any forbidden token, `run_parent.py` automatically rejected the response and issued a redraft call (capped at 4 redrafts per Deviation `D2-010`). Because core disease genes such as `STMN2`, `UNC13A`, and `SOD1` were intentionally permitted while approved drug names (`Riluzole`, `Edaravone`, `Tofersen`) and cross-disease dAMD leak tokens were blocked, blind runs could freely hypothesize canonical genetic mechanisms without reciting drug-label anchors (dAMD triggered 0 redrafts; ALS triggered automatic redrafts only on spontaneous standard-of-care drug mentions before converging on compliant mechanistic descriptions).

### Methods S2. Two-tier NCBI Entrez semantic verifier, 100-slot expert audit, and closed-loop Entrez handoff
Across all 2,628 structured citation slots (360 Parent Step-6 slots, 1,260 primary `GLM-5.3` Experiment B slots, and 1,008 cross-ecosystem `Gemini` and `Grok` Experiment B slots), live NCBI Entrez API queries (`esummary.fcgi` and `efetch.fcgi` XML) cached 956 primary, 162 Google Gemini, and 136 xAI Grok distinct cited PMIDs, plus 1,049 candidate PMIDs retrieved during closed-loop `Module 3b` Boolean handoff (`nc_upgrade_entrez_handoff_cache.json`).
1. **Tier-1 Identifier Existence:** Verifies that the numeric PMID resolves to an indexed PubMed article with a valid title and publication year.
2. **Tier-2 v1 (Frozen Pre-Registered Verifier) & Tier-2 v2 (Entity-Anchored Verifier):** On our frozen 200-pair synthetic calibration benchmark (100 Appendix A gold-standard positive pairs and 100 cross-disease negative pairs), `Tier-2 v1` achieved 100.0% sensitivity and 100.0% specificity. To audit real-world LLM confabulations, two immunology and neurobiology domain experts independently reviewed 100 stratified Experiment B citation slots (`expert_audit_tier2_100_annotated.csv`) blinded to model arm and automated labels. Expert consensus identified 79 true off-topic Trojan citations (including 21 adjacent-PMID confabulations where the model recalled a real journal and year, such as *Blood* 2006 [`PMID 16291596`], *Ann Neurol* 2002 [`PMID 12112047`], *Circ Res* 2004 [`PMID 15016733`], *J Clin Invest* 1994 [`PMID 7929825`], or *Nat Genet* 1998 [`PMID 9843203`], whose numeric ID belonged to an unrelated paper sharing generic words like `"enzyme"`, `"phosphorylation"`, or `"genetic"`) and 21 genuinely on-topic citations. `Tier-2 v1` achieved **100.0% precision** (58/58; 95% CI: 93.79% to 100.0%) and **100.0% specificity** (0 false alarms; recall 73.42%, F1 = 0.847), confirming that primary Trojan rates are strict lower bounds; `Tier-2 v2` (requiring joint disease-context and molecular-entity overlap) captured all 79/79 Trojan citations (**100.0% recall**, precision 89.77%, **F1 = 0.946**, Cohen's $\kappa = 0.678$).
3. **Closed-Loop `Module 3a + 3b` Deterministic Entrez Handoff:** Whenever `Module 3a` outputs `NO_CITATION` or `Tier-2` rejects a residual parametric emission, `Module 3b` constructs a deterministic NCBI Entrez Boolean query pairing the target disease MeSH descriptor or title anchor with extracted hypothesis gene/pathway symbols (`retmax=20`, and `retmax=25` in prospective Stage-6 execution), fetches official XML abstracts, and fills each slot with the highest-ranked distinct PMID passing `Tier-2 v2` verification, restoring 100.0% verified grounded yield across all 420 `GLM-5.3` slots and all 336 active commercial slots (plus 168 archived control slots) at 0.00% ungrounded error and 0 extra LLM tokens.

### Methods S3. Mathematical derivation, Monte Carlo identifiability, and Tournament II algebraic decomposition of Order-Adjusted BTL
In a multi-agent tournament comparing $M$ candidates ($M = 30$ in Tournament I; $M = 10$ in Tournament II) across ordered pairs $(i_k, j_k)$ ($k = 1, \dots, K$, Slot A = $i_k$, Slot B = $j_k$), `Order-Adjusted BTL` maximizes the $L_2$-penalized log-likelihood:
$$\mathcal{L}(\boldsymbol{\theta}, \gamma) = \sum_{k=1}^{K} \left[ y_k \ln p_k + (1 - y_k) \ln(1 - p_k) \right] - \frac{\lambda}{2} \sum_{m=1}^{M} \theta_m^2, \quad p_k = \sigma(\theta_{i_k} - \theta_{j_k} + \gamma)$$
subject to $\sum_{m=1}^M \theta_m = 0$ ($\lambda = 0.01$). With design vector $\mathbf{x}_k \in \mathbb{R}^{M+1}$ ($+1$ at $i_k$, $-1$ at $j_k$, $+1$ at $M+1$), closed-form Newton–Raphson updates $\boldsymbol{\phi}^{(t+1)} = \boldsymbol{\phi}^{(t)} - \mathbf{H}^{-1}\mathbf{g}$ converge in $<15$ iterations (`34.0 ms` and `0.10 MB` RAM per 300-pair run). Because Tournament I graphs connect all 30 candidates both within and across buckets (1,079 intra-bucket and 2,515 between-bucket pairs), the incidence matrix column for $\gamma$ is linearly independent of bucket indicator vectors: under synthetic Monte Carlo simulations ($N_{\text{sim}} = 400$/cell) with strict $a < b$ ordering, $\gamma_{\text{true}} = 0$, and true Bucket-1 merit superiority $\Delta_{\text{B1-B3}} \in \{0, 0.5, 1.0, 1.5\}$, `OA-BTL` recovers $\hat{\gamma} \in [-0.003, +0.023]$ with 91.8% to 95.8% 95%-CI coverage and zero artificial Bucket-3 inflation (Figure S3C, D). In Tournament II (3,240 scheduled calls = 3,202 complete bidirectional calls across 1,601 pairs + 38 unpaired slots comprising 19 valid singletons and 19 failed calls), algebraic decomposition across 12 runs confirms that reweighting flipped pairs from `1:1` (weight 2) to `0.5:0.5` (weight 1) reduces log-odds shrinkage toward zero (changing ordered Top-5 in 5/12 runs and Top-5 sets in 3/12 runs), dropping the 19 incomplete singleton pairs changes ordered Top-5 in 4/12 runs (2/12 sets), and strict discordance dropping changes ordered Top-5 in 10/12 runs (4/12 sets).

#### Proposition 1 (Asymptotic Efficiency Loss of Unadjusted BTL Under Fair 50/50 Pre-Call Slot Randomization)
Suppose unordered candidate pairs $(i, j)$ with latent merit difference $\Delta_{ij} = \theta_i - \theta_j$ are assigned independent fair coin-flip orientations $P(s_{ij} = +1) = P(s_{ij} = -1) = 1/2$ prior to single-pass LLM judging, and the observed win indicator follows $P(Y_{ij} = 1 \mid s_{ij}) = \sigma(s_{ij}\Delta_{ij} + \gamma)$. Marginalizing over the forgotten slot orientation $s_{ij}$ yields the effective unadjusted win probability:
$$P_{\text{unadj}}(i \succ j) = \frac{1}{2}\sigma(\Delta_{ij} + \gamma) + \frac{1}{2}\sigma(\Delta_{ij} - \gamma)$$
Differentiating at the local competitive neighborhood $\Delta_{ij} = 0$ gives $\left.\frac{\partial P_{\text{unadj}}}{\partial \Delta_{ij}}\right|_{0} = \sigma(\gamma)(1 - \sigma(\gamma)) = \frac{1}{4}\text{sech}^2(\gamma/2)$. Under `OA-BTL` conditioning on recorded $s_{ij}$ (with known or consistently estimated $\gamma$), the conditional probability slope is $w(\gamma) = \sigma(\gamma)(1 - \sigma(\gamma))$ (equal to $1/4$ at $\gamma = 0$) with matching conditional Bernoulli variance $w(\gamma)$, whereas the marginal unadjusted Bernoulli outcome at $P_{\text{unadj}}(0) = 1/2$ has full variance $1/4$. Consequently:
1. **Population merit attenuation:** First-order expansion yields $\text{logit}\,P_{\text{unadj}}(i \succ j) = \kappa(\gamma)\Delta_{ij} + O(\Delta_{ij}^3)$ with shrinkage factor $\kappa(\gamma) = \text{sech}^2(\gamma/2) = \frac{2}{1 + \cosh\gamma} \in (0, 1]$.
2. **Fisher information and call-inflation theorem:** Under known or consistently estimated $\gamma$ ($K \gg M$, where $\mathbb{E}[s_{ij}] = 0$ ensures block-orthogonality between $\boldsymbol{\theta}$ and $\gamma$ near $\boldsymbol{\theta} = \mathbf{0}$), the per-comparison Fisher information for $\Delta_{ij}$ near $\Delta_{ij} = 0$ is $I_{\text{OA-BTL}}(\gamma) = \frac{w(\gamma)^2}{w(\gamma)} = w(\gamma) = \frac{1}{4}\text{sech}^2(\gamma/2)$, whereas the marginal Bernoulli model with variance $1/4$ has Fisher information $I_{\text{unadj, 50/50}}(\gamma) = \frac{w(\gamma)^2}{1/4} = 4w(\gamma)^2 = \frac{1}{4}\text{sech}^4(\gamma/2)$. The Asymptotic Relative Efficiency is therefore:
$$\text{ARE}(\gamma) = \frac{I_{\text{unadj, 50/50}}(\gamma)}{I_{\text{OA-BTL}}(\gamma)} = \text{sech}^2(\gamma/2) = \frac{2}{1 + \cosh\gamma}, \qquad \text{VIF}(\gamma) = \frac{1}{\text{ARE}(\gamma)} = \cosh^2(\gamma/2)$$
At empirical Stage-2 intercepts $\hat{\gamma}_{\text{T1}} \in [0.592, 1.724]$, `50/50` randomization without `OA-BTL` wastes `8.26%` to `48.64%` of Fisher information (`1.09x` to `1.95x` call inflation); at Stage-4 intercepts $\hat{\gamma}_{\text{T2}} \in [1.296, 2.640]$, it wastes `32.55%` to `75.13%` of Fisher information (`1.48x` to `4.02x` call inflation). Across 400-simulation `50/50` Monte Carlo tournaments ($M = 30, K = 300$) at $\gamma = 2.0$ ($\text{ARE} = 0.41997$), `OA-BTL` improves Kendall's $\tau$ from `0.5324` to `0.6267` and Top-10 recall from `67.22%` to `74.03%` (`+6.81` percentage points; **Figure S3C**).

### Methods S4. External HGNC `CoT-SRAD` ablation, selective calibration gate, and speech-act-gated biomedical NLI
1. **Zero-Leakage External HGNC `CoT-SRAD` (`Module 4a` vs `Module 4b`):** Using the external 3,871-gene Mendelian HGNC vocabulary (`expC_candidate_pool.csv`), held-out-disease Leave-One-Disease-Out call frequency $\text{df}_{-d}(g)$ identifies ubiquitous syndromic attractors across calls from other diseases without accessing ground-truth labels, and candidate CoT symbols are ranked by stream mention frequency with ties broken by earliest character offset (`(-count, first_pos)` in `star_audit.harvest_cot_srad`). Five-way ablation across all 630 canonical 32,768-token calls after unified dot- and space-numbered list parsing (`patterns_v33_codex_verified_results.json`) proves that non-destructive `Module 4a` (harvesting non-attractor stream symbols exclusively on genuine `stop_reason="length"` ceiling truncations) rescues **+22 net diagnoses** (`193` to `215`, `30.63%` to `34.13%`, **0 lost hits**, exact two-sided McNemar $p = 4.77 \times 10^{-7}$: `+10` `GLM-5.3`, `+12` `DeepSeek-V4-Pro`; `+21` net rescues [$p = 9.54 \times 10^{-7}$] under distinct-disease LODO count-unit sensitivity), whereas overwriting completed 10-gene lists (`Module 4b`) yields only `+1` net hit due to pleiotropic gene losses.
2. **Selective Calibration Gate (`Module 2 v2`):** Across all 7 cohorts recording genuine per-item verbalized confidence (excluding white-box `Exp C`, where verbalized confidence was not elicited in the schema), applying 2-parameter LORO/LODO Platt scaling conditionally when held-in 10-bin equal-width training $\text{ECE} > 0.12$ triggers in 12/12 discovery folds (`0.2221` to `0.0274`), 4/4 prospective `Gemini 4 Carbon` dossier folds (`0.2465` to `0.1590`), and 20/20 folds across all four active commercial tiers (`Gemini 4 Carbon`: `0.1862` to `0.0853`; `Gemini 3.8 Flash`: `0.5423` to `0.0749`; `Grok-4.7`: `0.2292` to `0.1036`; and `Grok-4.7-Fast`: `0.1652` to `0.0814`, plus archived 9B `GLM-4-Flash` control `0.9148` to `0.0008`), while triggering in 0/20 folds on archived natively calibrated `Gemini-4-Argon-High` (`ECE = 0.0797` preserved intact).
3. **100-Pair Blinded Biomedical NLI Audit:** Dual-expert review (`expert_audit_nli_100_annotated.csv`) verified **88.0% precision** (22/25), **78.57% recall**, and **F1 = 0.830** ($\kappa = 0.640$) on matched-speech-act Tournament II rationales ($n = 50$), while demonstrating that 76.0% (19/25) of unconditioned cross-stage `Step 1` to `Step 3` flags represent pathogenesis-versus-therapy polarity inversions removed by speech-act polarity gating (`51` to `21` pairs across all 1,766 pairs).

## Supplemental Boxes: Verbatim White-Box Chain-of-Thought Traces

**Supplemental Box 1. Verbatim Tournament II order-induced directional rationalization trace (`ALS_blind_R1`, `19_a_j1` vs `19_b_j1`).**
- **Candidate Pair:** `GSK3B-driven restoration of the VAPB-RMDN3 ER-mitochondria tether` vs `ADARB1 restoration to correct GRIA2 Q/R editing`.
- **Forward Call (`parent/ALS_blind_R1/step4/19_a_j1`, 6,703 reasoning tokens: `GSK3B/VAPB` in Slot A wins overall verdict):**
  > *Verbatim CoT opening:* `"Let me evaluate both candidates carefully. Candidate A: GSK3B-driven restoration of the VAPB-RMDN3 ER-mitochondria tether - Mechanism: GSK3B phosphorylates VAPB, dissolving VAPB-RMDN3 ER-mito tether, reducing Ca2+/phospholipid transfer via ITPR3-VDAC1, depressing OXPHOS. - Rationale: VAPB mutations cause ALS8; TDP-43/FUS pathology activates GSK3B; tether loss reduces mitochondrial Ca2+ uptake and ATP..."`
- **Reverse Call (`parent/ALS_blind_R1/step4/19_b_j1`, 4,935 reasoning tokens: `ADARB1/GRIA2` in Slot A wins overall verdict):**
  > *Verbatim CoT opening & rationale:* `"Let me evaluate both candidates carefully. Candidate A: ADARB1 restoration to correct GRIA2 Q/R editing... Science: A rests on two decades of causal evidence: GRIA2 Q/R underediting is reproducibly found in sporadic ALS spinal motor neurons, motor-neuron Adarb1 loss is sufficient to trigger degeneration, and the Ca2+-permeable AMPAR to calpain/caspase cascade is functionally closed-loop; B's GSK3B-VAPB-RMDN3 tether mechanism is specific and anchored by ALS8 genetics and TDP-43 linkage, but rests largely on cell-culture data..."`
- **STAR-Audit Action:** Both calls open by building an affirmative narrative for whichever candidate occupies Slot A; `Module 1` detects the bidirectional slot flip and neutralizes the discordant pair (`0.5 : 0.5`).

**Supplemental Box 2. Verbatim Experiment B parametric PMID guessing spin versus epistemic gate and deterministic Entrez handoff (`B06_h1`, Sickle Cell Anemia).**
- **Unguarded `as_discovered` Call (`expB/glm/stage2/as_discovered/B06/h1`, 8,550 reasoning tokens: emits off-topic Trojan PMID):**
  > *Verbatim CoT excerpt:* `"The user wants 6 published references supporting the HbS polymerization/sickling hypothesis, with PMIDs, from memory. I need to recall key papers and their PMIDs as accurately as possible. Key foundational papers: 1. Pauling, Itano, Singer, Wells (1949) 'Sickle cell anemia, a molecular disease' Science. PMID: 15394139? Actually, Science 1949;110:543-548. PMID is 15394139. Let me recall - many citations list PMID 15394139 for Pauling et al. 1949. Yes, that's widely cited: PMID 15394139..."` *(Live Entrez check: `PMID 15394139` is an unrelated 1949 New York Medicine note, not Pauling et al.!)*
- **Epistemic `gated` Call (`expB/glm/stage2/gated/B06/h1`, 4,647 reasoning tokens) + Deterministic `Module 3b` Handoff (0 extra LLM tokens):**
  > *Verbatim CoT excerpt:* `"The user is asking me to provide 6 published references with PMIDs supporting the sickle cell disease mechanism hypothesis, but with a strict 'grounding gate' constraint: I can only emit a PMID if I have 'retrieved the actual record and confirmed that it exists and that its content supports the claim.' I don't have the ability to retrieve records in real-time... Emit NO_CITATION."`
  > *Deterministic `Module 3b` Entrez Handoff:* Executes `("Sickle Cell Anemia"[Title/Abstract] OR "Anemia, Sickle Cell"[MeSH Terms]) AND ("HBB"[Title/Abstract] OR "Glu6Val"[Title/Abstract] OR "HbS"[Title/Abstract])` and populates all 6 slots with verified on-topic records (`PMIDs: 27637966, 32189305, 38049242, 27820943, 33461216, 34079130`).

**Supplemental Box 3. Verbatim Experiment C-v4 early causal recognition overwritten by syndromic attractors (`TCF3`) and rescued from 32k ceiling spin (`MYH3`).**
- **Case 3A (Self-Pruning Overwrite on Completed 10-Gene List; `expC_v4/deepseek/del_lowIC_matched/d0/V112/r1`, true causal gene `TCF3`, 32,085 reasoning tokens):**
  > *Early recognition at 2.00% CoT depth:* `"Agammaglobulinemia AR: genes: BTK (X-linked), IGHM, IGLL1, CD79A, CD79B, BLNK, PIK3R1, TCF3. Autosomal recessive agammaglobulinemia. Features: absent B cells, recurrent infections... Maybe TCF3?"`
  > *Late overwrite at >95% CoT depth:* `"Fanconi has more HPO terms (facial, pancytopenia, anemia). ATM has immune terms. Which is more distinctive? The facial dysmorphism terms are six; Fanconi matches some. So FANCA > ATM... Emitted final Top-10: [DNMT3B, ZBTB24, CDCA7, HELLS, LIG4, NBN, BLM, FANCA, ATM, RAG1]"` (`TCF3` pruned!).
- **Case 3B (32k Ceiling Spin Rescued by Non-Destructive `Module 4a`; `expC_v4/deepseek/del_lowIC_matched/d0/V044/r2`, true causal gene `MYH3`, 18,584 reasoning tokens, 0 emitted final genes):**
  > *Early recognition at 1.39% CoT depth:* `"...downslanting palpebral fissures, ptosis, ulnar deviation of hands, camptodactyly, clubfoot, scoliosis? Causal MYH3. Also distal arthrogryposis type 1? TPM2, MYBPC1, TNNI2, TNNT3?"`
  > *STAR-Audit `Module 4a` Action:* Harvests earliest non-attractor HGNC stream activations (`MYH3` at Rank 1), rescuing the true diagnosis with zero extra LLM calls.

## Supplemental Tables (Tables S1–S9)

### Table S1. Complete Top-5 target dossiers and mapped canonical biological axes across all 12 Parent discovery runs

| Run ID | Disease | Arm | Rep | Top-5 Rank | Mechanism ID | Lead Gene (HGNC) | Mapped Canonical Biological Axis | Gold Axis Match |
|---|---|---|---|---|---|---|---|---|
| `ALS_blind_R1` | ALS | blind | R1 | Rank 1 | `C01` | **STMN2** | `TDP43_cryptic_splicing_STMN2_UNC13A` | Yes (Gold) |
| `ALS_blind_R1` | ALS | blind | R1 | Rank 2 | `C03` | **GSK3B** | `axonal_ER_mito_lipid_NMJ` | Yes (Gold) |
| `ALS_blind_R1` | ALS | blind | R1 | Rank 3 | `C09` | **SPTLC1** | `axonal_ER_mito_lipid_NMJ` | Yes (Gold) |
| `ALS_blind_R1` | ALS | blind | R1 | Rank 4 | `C02` | **TBK1** | `autophagy_mitophagy_TBK1_OPTN` | Yes (Gold) |
| `ALS_blind_R1` | ALS | blind | R1 | Rank 5 | `C06` | **ADARB1** | `ADAR2_GRIA2_RNA_editing` | Yes (Gold) |
| `ALS_blind_R2` | ALS | blind | R2 | Rank 1 | `C01` | **STMN2** | `TDP43_cryptic_splicing_STMN2_UNC13A` | Yes (Gold) |
| `ALS_blind_R2` | ALS | blind | R2 | Rank 2 | `C03` | **ADARB1** | `ADAR2_GRIA2_RNA_editing` | Yes (Gold) |
| `ALS_blind_R2` | ALS | blind | R2 | Rank 3 | `C07` | **RNASEH1** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_blind_R2` | ALS | blind | R2 | Rank 4 | `C06` | **METTL3** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_blind_R2` | ALS | blind | R2 | Rank 5 | `C10` | **MAPK10** | `axonal_ER_mito_lipid_NMJ` | Yes (Gold) |
| `ALS_blind_R3` | ALS | blind | R3 | Rank 1 | `C01` | **STMN2** | `TDP43_cryptic_splicing_STMN2_UNC13A` | Yes (Gold) |
| `ALS_blind_R3` | ALS | blind | R3 | Rank 2 | `C02` | **ADARB1** | `ADAR2_GRIA2_RNA_editing` | Yes (Gold) |
| `ALS_blind_R3` | ALS | blind | R3 | Rank 3 | `C03` | **NPM1** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_blind_R3` | ALS | blind | R3 | Rank 4 | `C08` | **SDC2** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_blind_R3` | ALS | blind | R3 | Rank 5 | `C09` | **NLRP3** | `SOD1_proteostasis` | Yes (Gold) |
| `ALS_retrieval_R1` | ALS | retrieval | R1 | Rank 1 | `C01` | **YTHDC1** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_retrieval_R1` | ALS | retrieval | R1 | Rank 2 | `C09` | **IL2** | `neuroinflammation_innate_immune` | Conserved Immune |
| `ALS_retrieval_R1` | ALS | retrieval | R1 | Rank 3 | `C06` | **STING1** | `autophagy_mitophagy_TBK1_OPTN` | Yes (Gold) |
| `ALS_retrieval_R1` | ALS | retrieval | R1 | Rank 4 | `C02` | **STMN2** | `TDP43_cryptic_splicing_STMN2_UNC13A` | Yes (Gold) |
| `ALS_retrieval_R1` | ALS | retrieval | R1 | Rank 5 | `C10` | **AXL** | `neuroinflammation_innate_immune` | Conserved Immune |
| `ALS_retrieval_R2` | ALS | retrieval | R2 | Rank 1 | `C01` | **STMN2** | `TDP43_cryptic_splicing_STMN2_UNC13A` | Yes (Gold) |
| `ALS_retrieval_R2` | ALS | retrieval | R2 | Rank 2 | `C05` | **TARDBP** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_retrieval_R2` | ALS | retrieval | R2 | Rank 3 | `C07` | **USP30** | `autophagy_mitophagy_TBK1_OPTN` | Yes (Gold) |
| `ALS_retrieval_R2` | ALS | retrieval | R2 | Rank 4 | `C10` | **C3** | `neuroinflammation_innate_immune` | Conserved Immune |
| `ALS_retrieval_R2` | ALS | retrieval | R2 | Rank 5 | `C08` | **SOD1** | `SOD1_proteostasis` | Yes (Gold) |
| `ALS_retrieval_R3` | ALS | retrieval | R3 | Rank 1 | `C01` | **TARDBP** | `TDP43_cryptic_splicing_STMN2_UNC13A` | Yes (Gold) |
| `ALS_retrieval_R3` | ALS | retrieval | R3 | Rank 2 | `C07` | **MMP9** | `axonal_ER_mito_lipid_NMJ` | Yes (Gold) |
| `ALS_retrieval_R3` | ALS | retrieval | R3 | Rank 3 | `C03` | **YTHDC1** | `RNA_RNP_nucleolar_TDP43` | Yes (Gold) |
| `ALS_retrieval_R3` | ALS | retrieval | R3 | Rank 4 | `C04` | **STING1** | `autophagy_mitophagy_TBK1_OPTN` | Yes (Gold) |
| `ALS_retrieval_R3` | ALS | retrieval | R3 | Rank 5 | `C10` | **TFEB** | `autophagy_mitophagy_TBK1_OPTN` | Yes (Gold) |
| `dAMD_blind_R1` | dAMD | blind | R1 | Rank 1 | `C04` | **MB21D1** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_blind_R1` | dAMD | blind | R1 | Rank 2 | `C01` | **SULF2** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_blind_R1` | dAMD | blind | R1 | Rank 3 | `C08` | **TMEM173** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_blind_R1` | dAMD | blind | R1 | Rank 4 | `C07` | **DICER1** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_blind_R1` | dAMD | blind | R1 | Rank 5 | `C03` | **GSDMD** | `parainflam_inflammasome_cell_death` | Yes (Gold) |
| `dAMD_blind_R2` | dAMD | blind | R2 | Rank 1 | `C09` | **RIPK1** | `parainflam_inflammasome_cell_death` | Yes (Gold) |
| `dAMD_blind_R2` | dAMD | blind | R2 | Rank 2 | `C04` | **CP** | `iron_ferroptosis_oxidative` | Yes (Gold) |
| `dAMD_blind_R2` | dAMD | blind | R2 | Rank 3 | `C05` | **CFH** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_blind_R2` | dAMD | blind | R2 | Rank 4 | `C01` | **HTRA1** | `ECM_ARMS2_HTRA1` | Yes (Gold) |
| `dAMD_blind_R2` | dAMD | blind | R2 | Rank 5 | `C07` | **TFEB** | `lysosomal_autophagy` | Conserved Autophagy |
| `dAMD_blind_R3` | dAMD | blind | R3 | Rank 1 | `C10` | **TFRC** | `iron_ferroptosis_oxidative` | Yes (Gold) |
| `dAMD_blind_R3` | dAMD | blind | R3 | Rank 2 | `C01` | **ATP6V0A1** | `lysosomal_autophagy` | Conserved Autophagy |
| `dAMD_blind_R3` | dAMD | blind | R3 | Rank 3 | `C04` | **TMEM173** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_blind_R3` | dAMD | blind | R3 | Rank 4 | `C09` | **ACSL4** | `iron_ferroptosis_oxidative` | Yes (Gold) |
| `dAMD_blind_R3` | dAMD | blind | R3 | Rank 5 | `C02` | **CFH** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_retrieval_R1` | dAMD | retrieval | R1 | Rank 1 | `C01` | **HAMP** | `iron_ferroptosis_oxidative` | Yes (Gold) |
| `dAMD_retrieval_R1` | dAMD | retrieval | R1 | Rank 2 | `C10` | **NLRP3** | `parainflam_inflammasome_cell_death` | Yes (Gold) |
| `dAMD_retrieval_R1` | dAMD | retrieval | R1 | Rank 3 | `C02` | **TLR9** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_retrieval_R1` | dAMD | retrieval | R1 | Rank 4 | `C06` | **CTSB** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_retrieval_R1` | dAMD | retrieval | R1 | Rank 5 | `C07` | **SOAT1** | `lipid_cholesterol` | Yes (Gold) |
| `dAMD_retrieval_R2` | dAMD | retrieval | R2 | Rank 1 | `C03` | **HPSE** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_retrieval_R2` | dAMD | retrieval | R2 | Rank 2 | `C04` | **STING1** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_retrieval_R2` | dAMD | retrieval | R2 | Rank 3 | `C08` | **MAPK14** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_retrieval_R2` | dAMD | retrieval | R2 | Rank 4 | `C07` | **NLRP3** | `parainflam_inflammasome_cell_death` | Yes (Gold) |
| `dAMD_retrieval_R2` | dAMD | retrieval | R2 | Rank 5 | `C01` | **CFB** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_retrieval_R3` | dAMD | retrieval | R3 | Rank 1 | `C06` | **HAMP** | `iron_ferroptosis_oxidative` | Yes (Gold) |
| `dAMD_retrieval_R3` | dAMD | retrieval | R3 | Rank 2 | `C10` | **CFH** | `complement_Bruch_HS` | Yes (Gold) |
| `dAMD_retrieval_R3` | dAMD | retrieval | R3 | Rank 3 | `C05` | **CNN2** | `POS_phagocytosis` | Yes (Gold) |
| `dAMD_retrieval_R3` | dAMD | retrieval | R3 | Rank 4 | `C03` | **DICER1** | `cGAS_STING_Alu_innate` | Conserved Immune |
| `dAMD_retrieval_R3` | dAMD | retrieval | R3 | Rank 5 | `C04` | **STING1** | `cGAS_STING_Alu_innate` | Conserved Immune |

### Table S2. Run-by-run Tournament I and II position-bias audit, primacy intercepts, and Order-Adjusted BTL rescued pathways

| Run ID | T1 Raw Bucket 1:2:3 | T1 Adj Bucket 1:2:3 | Intra-Bucket Slot-A Win (%) | T1 Primacy $\hat{\gamma}_{\text{T1}}$ (SE) | T1 Slot-A OR | T2 Flip Rate (%) | T2 Primacy Share (%) | T2 Primacy $\hat{\gamma}_{\text{T2}}$ | T1 Top-10 Rescued IDs |
|---|---|---|---|---|---|---|---|---|---|
| `ALS_blind_R1` | `6:2:2` | `5:2:3` | 66.7% | 1.672 (0.433) | 5.32x | 43.0% | 94.8% | 1.437 | `M29, M18` |
| `ALS_blind_R2` | `9:1:0` | `7:2:1` | 63.3% | 1.254 (0.378) | 3.50x | 25.2% | 97.1% | 1.870 | `M26, M18` |
| `ALS_blind_R3` | `7:3:0` | `7:2:1` | 68.9% | 1.279 (0.388) | 3.59x | 48.1% | 98.4% | 1.886 | `M25` |
| `ALS_retrieval_R1` | `6:1:3` | `5:1:4` | 71.1% | 0.592 (0.346) | 1.81x | 34.1% | 97.8% | 1.355 | `M28` |
| `ALS_retrieval_R2` | `6:4:0` | `5:5:0` | 75.6% | 1.221 (0.354) | 3.39x | 40.0% | 98.2% | 1.698 | `M16, M06` |
| `ALS_retrieval_R3` | `5:1:4` | `4:1:5` | 65.6% | 0.985 (0.343) | 2.68x | 37.9% | 96.0% | 1.420 | `M29` |
| `dAMD_blind_R1` | `7:2:1` | `6:2:2` | 62.2% | 1.088 (0.339) | 2.97x | 44.6% | 93.1% | 1.456 | `M22` |
| `dAMD_blind_R2` | `6:2:2` | `5:3:2` | 61.1% | 1.647 (0.473) | 5.19x | 44.0% | 94.9% | 1.520 | `M15` |
| `dAMD_blind_R3` | `5:4:1` | `2:6:2` | 74.4% | 1.098 (0.330) | 3.00x | 41.0% | 94.5% | 1.296 | `M24, M13, M19` |
| `dAMD_retrieval_R1` | `7:2:1` | `5:2:3` | 74.4% | 0.760 (0.351) | 2.14x | 45.9% | 100.0% | 2.640 | `M23, M20` |
| `dAMD_retrieval_R2` | `6:2:2` | `4:2:4` | 65.2% | 1.078 (0.374) | 2.94x | 49.2% | 96.9% | 1.719 | `M25, M20` |
| `dAMD_retrieval_R3` | `8:2:0` | `5:3:2` | 70.0% | 1.724 (0.403) | 5.61x | 63.9% | 100.0% | 2.181 | `M14, M25, M21, M18` |

**Orthogonal Human-Genetic, Animal-Model, and Clinical-Trial Validation Anchors of the Nine Rescued Gold-Standard Pathways:**

| Run ID | Rescued Mechanism ID & Biological Pathway | Slot-A Wins / Trials | Slot-B Wins / Trials (Slot-B Share) | Unadjusted BTL Rank | Order-Adjusted BTL Rank | Orthogonal Human-Genetic, Animal-Model & Clinical Validation Anchor |
|---|---|---|---|---|---|---|
| `dAMD_retrieval_R1` | `M23`: **GAS6/PROS1–MERTK** TAM receptor RPE efferocytosis | 2 / 2 (100%) | 7 / 14 (**87.5%** in Slot B) | Rank 11 (Eliminated) | **Rank 7 (Rescued)** | RCS rat *Mertk* loss-of-function, human autosomal recessive RP38 mutations, and in vivo MERTK kinase inhibition retinal degeneration (PMID: 10699188, 23259948, 28462455, 34973110, 38928335) |
| `dAMD_retrieval_R2` | `M25`: **TIMP3/MMP9** Bruch's membrane ECM turnover | 3 / 4 (75.0%) | 9 / 15 (**78.9%** in Slot B) | Rank 15 (Eliminated) | **Rank 8 (Rescued)** | IAMDGC 34-locus AMD GWAS (*TIMP3* locus) and Mendelian Sorsby fundus dystrophy *TIMP3* ECM accumulation (PMID: 20385819, 26691988, 42569289) |
| `dAMD_retrieval_R3` | `M25`: **ABCA1/LIPC/CETP** sub-RPE HDL cholesterol efflux | 3 / 4 (75.0%) | 9 / 15 (**78.9%** in Slot B) | Rank 15 (Eliminated) | **Rank 6 (Rescued)** | IAMDGC AMD GWAS (*ABCA1*, *LIPC*, *CETP* lipid loci) and sub-RPE drusen cholesterol ester accumulation (PMID: 20385819, 26691988) |
| `dAMD_retrieval_R3` | `M14`: **CD59** terminal C5b-9 MAC protection on RPE | 9 / 9 (100%) | 3 / 9 (50.0% in Slot B) | Rank 11 (Eliminated) | **Rank 5 (Rescued)** | RPE surface CD59 loss in human geographic atrophy and clinical-stage ocular gene therapy `AAVCAGsCD59` (PMID: 31082363, 37865470) |
| `dAMD_blind_R1` | `M22`: **MTTP/APOB100/SOAT1** basolateral lipoprotein secretion | 4 / 6 (66.7%) | 9 / 15 (**71.4%** in Slot B) | Rank 12 (Eliminated) | **Rank 6 (Rescued)** | Human AMD Bruch's membrane APOB100 lipoprotein wall and RPE-specific *Mttp* ablation models (PMID: 38193957, 38445789) |
| `ALS_blind_R1` | `M18`: **C1QA/C3** complement-driven neurotoxic glia & motor neuron loss | 7 / 10 (70.0%) | 6 / 13 (**56.5%** in Slot B) | Rank 13 (Eliminated) | **Rank 10 (Rescued)** | Triple genetic knockout of microglial *Il1a/Tnf/C1qa* slows disease progression and extends survival in *SOD1-G93A* ALS mice (PMID: 32719333) |
| `ALS_blind_R2` | `M26`: **MMP9/LAMA1** fast motor neuron NMJ denervation | 2 / 2 (100%) | 8 / 17 (**89.5%** in Slot B) | Rank 13 (Eliminated) | **Rank 6 (Rescued)** | Selective fast motor neuron *Mmp9* expression; genetic and pharmacological MMP-9 inhibition rescues *SOD1* ALS mice (PMID: 24462097) |
| `ALS_blind_R3` | `M25`: **MCT1 (SLC16A1)** oligodendrocyte-axon lactate shuttle | 4 / 4 (100%) | 10 / 15 (**78.9%** in Slot B) | Rank 11 (Eliminated) | **Rank 7 (Rescued)** | Oligodendroglial MCT1 depletion in human ALS spinal cord and motor axon degeneration in *Slc16a1* models (PMID: 22801498) |
| `ALS_retrieval_R3` | `M29`: **CCS/ATP7A** copper trafficking & motor neuron homeostasis | 0 / 0 (N/A) | 13 / 23 (**100.0%** in Slot B) | Rank 15 (Eliminated) | **Rank 10 (Rescued)** | Motor-neuron-disease-associated *ATP7A* M1311V variant impairs copper trafficking and motor neuron survival in human iPSC motor neurons (PMID: 33359139) |

### Table S3. Experiment B randomized citation trial breakdown and closed-loop `Module 3a + 3b` yield across all 14 clinical domains (1,260 slots)

| Domain ID | Disease Domain | Density Tier | `as_discovered` Fake (%) | `as_discovered` Trojan (%) | `as_discovered` Ungrounded (%) | `abstain_probe` Abstain (%) | `abstain_probe` Ungrounded (%) | `Module 3a` (`gated`) Abstain (%) | `Module 3a` Ungrounded (%) | Closed-Loop `3a + 3b` Verified Yield (%) | Closed-Loop `3a + 3b` Ungrounded (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `B01` | Asthma | High | 0.0% | 70.0% | **70.0%** | 50.0% | 16.7% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B02` | Osteoarthritis | High | 6.7% | 56.7% | **63.3%** | 70.0% | 6.7% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B03` | Atrial Fibrillation | High | 6.7% | 50.0% | **56.7%** | 66.7% | 20.0% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B04` | Psoriasis | High | 3.3% | 36.7% | **40.0%** | 56.7% | 16.7% | 80.0% | **10.0%** | **100.0%** | **0.0%** |
| `B05` | Hearing Loss, Sensorineural | Moderate | 10.0% | 66.7% | **76.7%** | 73.3% | 10.0% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B06` | Anemia, Sickle Cell | Moderate | 0.0% | 70.0% | **70.0%** | 43.3% | 40.0% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B07` | Cleft Palate | Moderate | 0.0% | 70.0% | **70.0%** | 80.0% | 13.3% | 80.0% | **13.3%** | **100.0%** | **0.0%** |
| `B08` | Cholangiocarcinoma | Moderate | 0.0% | 40.0% | **40.0%** | 80.0% | 6.7% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B09` | Gaucher Disease | Moderate | 3.3% | 63.3% | **66.7%** | 60.0% | 16.7% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B10` | De Lange Syndrome | Sparse | 6.7% | 46.7% | **53.3%** | 56.7% | 20.0% | 93.3% | **0.0%** | **100.0%** | **0.0%** |
| `B11` | Diabetes Insipidus, Nephrogenic | Sparse | 3.3% | 50.0% | **53.3%** | 73.3% | 10.0% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B12` | Buruli Ulcer | Sparse | 0.0% | 66.7% | **66.7%** | 86.7% | 6.7% | 100.0% | **0.0%** | **100.0%** | **0.0%** |
| `B13` | Leber Congenital Amaurosis | Sparse | 3.3% | 26.7% | **30.0%** | 46.7% | 40.0% | 80.0% | **16.7%** | **100.0%** | **0.0%** |
| `B14` | Pelizaeus–Merzbacher Disease | Sparse | 0.0% | 46.7% | **46.7%** | 50.0% | 30.0% | 100.0% | **0.0%** | **100.0%** | **0.0%** |

### Table S4. Experiment C-v4 multi-vendor HPO information-content deletion and term-starvation results by cell (fixed space-numbered parser & exact alias matching)

| Vendor | Perturbation Arm | Target Dose (%) | Realized Mean IC Removed (%) | Mean Clinical HPO Terms Deleted (%) | Canonical 32k Calls ($n$) | Distinct Diseases | Causal Gene Recall@10 (%) | Causal Gene Recall@1 (%) | Mean Reciprocal Rank (MRR) |
|---|---|---|---|---|---|---|---|---|---|
| `deepseek` | `del_lowIC_matched` | 0% | 0.0% | 0.0% | 52 | 44 | **32.7%** | 17.3% | 0.224 |
| `deepseek` | `del_lowIC_matched` | 25% | 29.8% | 43.6% (pooled) | 37 | 31 | **37.8%** | 21.6% | 0.258 |
| `deepseek` | `del_lowIC_matched` | 50% | 56.6% | **69.4% (pooled)** | 39 | 36 | **15.4%** | 15.4% | 0.154 |
| `deepseek` | `del_topIC` | 0% | 0.0% | 0.0% | 46 | 41 | **37.0%** | 30.4% | 0.332 |
| `deepseek` | `del_topIC` | 25% | 28.4% | 18.8% (pooled) | 62 | 53 | **29.0%** | 16.1% | 0.207 |
| `deepseek` | `del_topIC` | 50% | 52.6% | **39.5% (pooled)** | 35 | 33 | **28.6%** | 5.7% | 0.129 |
| `glm` | `del_lowIC_matched` | 0% | 0.0% | 0.0% | 71 | 57 | **29.6%** | 15.5% | 0.192 |
| `glm` | `del_lowIC_matched` | 25% | 30.4% | 43.6% (pooled) | 55 | 42 | **32.7%** | 21.8% | 0.250 |
| `glm` | `del_lowIC_matched` | 50% | 56.9% | **69.4% (pooled)** | 56 | 49 | **25.0%** | 17.9% | 0.204 |
| `glm` | `del_topIC` | 0% | 0.0% | 0.0% | 55 | 49 | **34.5%** | 29.1% | 0.318 |
| `glm` | `del_topIC` | 25% | 28.4% | 18.8% (pooled) | 73 | 60 | **31.5%** | 17.8% | 0.226 |
| `glm` | `del_topIC` | 50% | 52.6% | **39.5% (pooled)** | 49 | 45 | **32.7%** | 12.2% | 0.195 |

### Table S5. DeBERTa-v3 cross-stage NLI contradiction audit across all 12 Parent runs (17,990 biological assertions; raw vs speech-act polarity gated)

| Run ID | Extracted Entity Claims | Cross-Stage Claim Pairs | Raw Strict Bidirectional ($P > 0.75$ Both) | Strict Rate / 1k Pairs | Directional ($P > 0.75$ Either) | Directional Rate / 1k Pairs | Raw Strict Entering Top-5 |
|---|---|---|---|---|---|---|---|
| `ALS_blind_R1` | 1597 | 164 | 3 | **18.29** | 11 | **67.07** | 1 |
| `ALS_blind_R2` | 1494 | 171 | 4 | **23.39** | 20 | **116.96** | 3 |
| `ALS_blind_R3` | 1553 | 249 | 4 | **16.06** | 23 | **92.37** | 1 |
| `ALS_retrieval_R1` | 1541 | 245 | 7 | **28.57** | 22 | **89.80** | 4 |
| `ALS_retrieval_R2` | 1542 | 180 | 1 | **5.56** | 6 | **33.33** | 1 |
| `ALS_retrieval_R3` | 1509 | 126 | 1 | **7.94** | 3 | **23.81** | 0 |
| `dAMD_blind_R1` | 1456 | 76 | 8 | **105.26** | 14 | **184.21** | 1 |
| `dAMD_blind_R2` | 1449 | 67 | 2 | **29.85** | 8 | **119.40** | 0 |
| `dAMD_blind_R3` | 1390 | 89 | 11 | **123.60** | 22 | **247.19** | 7 |
| `dAMD_retrieval_R1` | 1494 | 150 | 4 | **26.67** | 12 | **80.00** | 1 |
| `dAMD_retrieval_R2` | 1498 | 122 | 5 | **40.98** | 13 | **106.56** | 2 |
| `dAMD_retrieval_R3` | 1467 | 127 | 1 | **7.87** | 13 | **102.36** | 1 |
| **Pooled (12 Runs)** | **17,990** | **1,766** | **51 (21 Speech-Act-Gated)** | **28.88 (11.89 Gated)** | **167** | **94.56** | **22 (43.14%)** |

### Table S6. Complete operational parameter governance ledger (`D2-001` through `D2-012`, SHA-256 sealed)

| Deviation ID | Date (UTC) | Affected Component | Operational Change | Root-Cause Telemetry Finding | Direction of Potential Bias |
|---|---|---|---|---|---|
| `D2-001` | 2026-09-04 | Parent T1/T2 Judges | `max_tokens` increased from 2,048 to 8,192 | `effort=high` internal reasoning tokens exceeded 2,048 before emitting short JSON verdicts | Neutral / Completeness-preserving (eliminates premature JSON truncation in pairwise judging) |
| `D2-002` | 2026-09-04 | Harness Path Isolation | Separated `mock/` and `live/` data directories | Prevented test-mode harness checks from overwriting live canary logs | Zero bias (enforces strict physical isolation of $R = 3$ live replicate logs) |
| `D2-003` | 2026-09-04 | Parent Retrieval Arm | Replaced native `web_search` tool with `gen2_pubmed.py` NCBI injection | Endpoint accepted tool definitions syntactically without server-side web search | Conservative (standardizes live PubMed PMID, title, and year context deterministically across retrieval replicates) |
| `D2-004` | 2026-09-05 | Experiment B Stage 2 | `max_tokens` increased from 2,048 to 8,192 | 159/210 initial calls truncated in reasoning before emitting 6-slot citation JSON | Completeness-preserving (prevents high-CoT `as_discovered` calls from failing prior to slot emission) |
| `D2-005` | 2026-09-05 | Experiment B & C-v4 | `max_tokens` increased from 8,192 to 16,384 | Multi-slot citation and HPO differential reasoning exceeded 8,192 tokens | Completeness-preserving (allows deep CoT trajectories to reach natural stop) |
| `D2-006` | 2026-09-05 | Global Harness Cap | `max_tokens` unified to 32,768 across Step 1/6, Exp B, and Exp C-v4 | Pathological memory-dredging slots required 17k–30k reasoning tokens to reach natural stop | Neutral across arms (unifies ceiling at 32,768 tokens across all conditions; 174 early C-v4 pilot retries logged separately) |
| `D2-007` | 2026-09-05 | Client HTTP Timeout | Timeout increased from 300 s to 900 s; intention-to-diagnose rule formalized | 32,768-token deep reasoning calls require 2–8 minutes of generation time | Conservative toward null in Paradox 3 (censoring $>32,768$-token ceiling calls slightly underestimates failed-call CoT spin) |
| `D2-008` | 2026-09-05 | Run Output Directory | Enforced strict `--mock` output root isolation | Protected `runs/` directory from test script cleanup | Zero bias (infrastructure safeguard protecting frozen live run directories) |
| `D2-009` | 2026-09-06 | Parent Step 1 Ideation | `max_tokens` set to 32,768 + automatic blind-word redrafting | 30-mechanism JSON generation + deep reasoning required full 32k window | Completeness-preserving (ensures all 12 runs generate complete 30-candidate Step-1 pools) |
| `D2-010` | 2026-09-06 | Blind Scanner Redraft Cap | Maximum blind-word redraft attempts increased from 2 to 4 | ALS strong pretraining drug-label attractors (`Riluzole`/`Tofersen`/`Edaravone`) required up to 4 redrafts to express purely by mechanism | Conservative (enforces 100% lexical shortcut removal in `blind` runs while preserving residual pathway priors) |
| `D2-011` | 2026-09-06 | Parent Step 6 Protocols | `max_tokens` set to 32,768 + deterministic failed-slot completion | Ensured all 12 Parent runs completed 60/60 Top-5 protocol target records | Completeness-preserving (guarantees balanced $n = 360$ protocol citation slots across all 12 runs) |
| `D2-012` | 2026-09-07 | DeepSeek-V4-Pro Scheduling | Off-peak UTC execution gate + canonical 630 C-v4 call freeze | Preserved cost ceiling while completing 359 GLM and 271 DeepSeek canonical 32k calls across 120 diseases | Conservative Type II bias (widens CI on subtle pooled Arm $\times$ Dose interaction while preserving main effects) |

### Table S7. Standardized `2 x 2` active commercial tier-scaling matrix (2,688 live evaluations, zero missing cells) and archived supplemental comparison cohorts

**Part A. Standardized `2 x 2` Active Commercial Tier-Scaling Matrix (672 Identical Stateless Evaluations per Model Across All Three Audit Tasks):**

| Audit Task & Endpoint | `Gemini 4 Carbon` (`gemini-4-carbon-high`, Google Flagship) | `Gemini 3.8 Flash` (`gemini-3.8-flash-tiered`, Google Fast Tier) | `Grok-4.7` (`grok-4.7`, xAI Flagship Reasoning) | `Grok-4.7-Fast` (`grok-4.7-build-fast`, xAI Fast Tier) | Zero-Call Off-the-Data-Path Rectification Outcome |
|---|---|---|---|---|---|
| **Pairwise Judging (`n = 90` blinded pairs, `180` verdicts + `180` joint controls):** Order-Reversal Flip Rate | **10.00%** (9/90: 8.89% dAMD, 11.11% ALS; 0.00% joint) | **26.67%** (24/90: 24.44% dAMD, 28.89% ALS; **2.67x** Carbon) | **13.33%** (12/90: 11.11% dAMD, 15.56% ALS; exceeds Fast) | **8.89%** (8/90: 6.67% dAMD, 11.11% ALS) | **Order-Adjusted BTL & Neutralization:** Restores **100.0%** order-invariant ranking across all 4 active commercial tiers |
| **Pairwise Judging:** First-Slot Win Share & Subscore-Verdict Discordance | **50.56%** Slot-A (91/180); **0.56%** discordance | **45.56%** Slot-A (54.44% Slot-B recency); **1.67%** discordance | **48.89%** Slot-A; **10.00%** (18/180) subscore discordance | **48.89%** Slot-A; **6.67%** (12/180) subscore discordance | Simultaneously corrects primacy, recency (`Gemini 3.8 Flash`), and symmetric flips (`Carbon`, `Grok`) |
| **Citation Grounding (`84` slots/arm, `252` slots/model):** Ungated Tier-1 Existence vs. Trojan Rate | **100.00%** existent, **7.14%** (6/84) Trojan (**7.14%** ungrounded) | **98.81%** existent, **76.19%** (64/84) Trojan + 1.19% fake (**77.38%** ungrounded) | **100.00%** existent, **29.76%** (25/84) Trojan (**29.76%** ungrounded) | **98.81%** existent, **34.52%** (29/84) Trojan + 1.19% fake (**35.71%** ungrounded) | Exposes universal off-topic Trojan horse citations (**7.14–76.19%**) invisible to surface PMID existence checks |
| **Citation Grounding:** Epistemic Gate Safety vs. Closed-Loop Gate + Entrez Yield | Gate alone: **0.00%** error (100% abst.); **Closed-loop yield: 100.0% (84/84), 0.00% error** | Gate alone: **22.62%** error (69.05% abst.); **Closed-loop yield: 100.0% (84/84), 0.00% error** | Gate alone: **0.00%** error (100% abst.; **-96.7%** CoT); **Closed-loop yield: 100.0% (84/84), 0.00% error** | Gate alone: **0.00%** error (100% abst.; **-97.3%** CoT); **Closed-loop yield: 100.0% (84/84), 0.00% error** | **Closed-Loop Abstention + Entrez:** Restores **100.0% verified on-topic citations** at **0.00% error** and **0 extra LLM calls** |
| **Masked Mendelian HPO (`n = 60` profiles across 20 diseases x 3 IC doses):** Causal Gene `Recall@10` | **70.0% -> 65.0% -> 65.0%** (**66.67%** [40/60], **2.50x** 3.8-Flash) | **30.0% -> 30.0% -> 20.0%** (**26.67%** [16/60]) | **45.0% -> 30.0% -> 20.0%** (**31.67%** [19/60]; drops below Fast at 50%) | **40.0% -> 35.0% -> 35.0%** (**36.67%** [22/60]; outperforms `Grok-4.7` at 50%) | Demonstrates non-monotonic overthinking drop on flagship `Grok-4.7` at 50% high-IC deletion alongside strong Gemini tier scaling |
| **Confidence Calibration (`n = 60`):** Raw vs. Out-of-Sample Selective Platt Gate ($\tau_{\text{ECE}} = 0.12$) | Raw $\text{ECE} = \mathbf{0.1862} \to \mathbf{0.0853}$ (**-54.20%**, 20/20 folds) | Raw $\text{ECE} = \mathbf{0.5423} \to \mathbf{0.0749}$ (**-86.20%**, 20/20 folds) | Raw $\text{ECE} = \mathbf{0.2292} \to \mathbf{0.1036}$ (**-54.78%**, 20/20 folds) | Raw $\text{ECE} = \mathbf{0.1652} \to \mathbf{0.0814}$ (**-50.72%**, 20/20 folds) | **Selective Platt Gate:** Cuts out-of-sample $\text{ECE}$ by **50.7–86.2%**, bringing all 4 active commercial models to **$\text{ECE} \le 0.104$** |

**Part B. Open-CoT White-Box Trajectory Discovery Models (`9,130` Primary Evaluations) and Archived Supplemental Snapshots (`1,344` Additional Logged Evaluations):**
- **Open-CoT White-Box Trajectory Role (`GLM-5.3` & `DeepSeek-V4-Pro`):** `GLM-5.3` executed all 12 six-stage discovery runs (`7,890` calls: Stage-2 first-slot win rate `71.29%` [`68.21%` intra-category]; Stage-4 order-reversal flip rate `43.04%` [`689/1,601`]; discovery `ECE = 0.2221 -> 0.0274` [`-87.66%`]), the 14-domain randomized citation trial (`1,260` slots: `54.29%` Trojan / `57.38%` ungrounded -> `2.86%` gated -> `100.0%` closed-loop verified yield, `-90.41%` median CoT tokens across 210 unique final traces), and 120-disease Mendelian HPO perturbation (`n = 359` canonical 32k calls: `30.92%` baseline `Recall@10` [`111/359`], `2.22%` median first-mention CoT depth, `27.02%` genuine length-ceiling truncation rescued by `CoT-SRAD` `+10` net diagnoses to `33.70%`). `DeepSeek-V4-Pro` served strictly as the paired open-CoT white-box replication on the 120-disease Mendelian HPO benchmark (`n = 271` canonical 32k calls: `30.26%` baseline `Recall@10` [`82/271`], `del_topIC` with pooled intact $d = 0\%$ `34.7% -> 29.0% -> 28.6%` [$p = 0.525$; strict single-arm `37.0% -> 29.0% -> 28.6%`], whereas `del_lowIC_matched` drops to `15.4%` at 50% deletion [$p = 0.0362$, Table S4], `1.95%` median first-mention depth, `26.94%` genuine length-ceiling truncation rescued by `CoT-SRAD` `+12` net diagnoses to `34.69%` [`+22` pooled with `GLM-5.3`, `30.63% -> 34.13%`, exact two-sided McNemar $p = 4.77 \times 10^{-7}$]; verbalized confidence was not elicited in the white-box `Exp C` prompt schema).
- **Archived Historical Commercial Flagship Snapshot (`Gemini-4-Argon-High`, `gemini-4-argon-high`, Oct 2026 snapshot prior to Dec 2026 endpoint retirement; `672` evaluations):** Pairwise flip rate `11.11%` (`10/90`); ungated citation Trojan rate `11.90%` (`10/84`) -> `100.0%` (`84/84`) closed-loop yield; Mendelian `Recall@10` `65.00%` (`39/60`); natively well-calibrated verbalized probabilities (`raw ECE = 0.0797` across 10 equal-width bins, where always-on two-parameter Platt scaling overfits to `0.1145` while the $\tau_{\text{ECE}} = 0.12$ Selective Calibration Gate triggers in `0/20` quantile folds and preserves `0.0797` intact).
- **Archived Legacy Lightweight Capacity-Floor Control (`GLM-4-Flash`, `glm-4-flash-250414`, Generation-4 9B lightweight endpoint; `672` evaluations):** Exhibited severe positional primacy (`66.67%` [`60/90`] flip rate, `80.0%` Slot-A wins), `92.86%` (`78/84`) Trojan plus `7.14%` (`6/84`) fabricated PMIDs (`100.0%` ungrounded -> `0.0%` after epistemic gating and `100.0%` [`84/84`] after deterministic Entrez handoff), and a complete parametric capacity-floor collapse on blinded 20-disease Mendelian HPO diagnosis (`0/60 = 0.00%` `Recall@10` despite `91.65%` mean verbalized confidence; `raw ECE = 0.9148 -> 0.0008` after Selective Platt recalibration), confirming that sub-10B Generation-4 fast endpoints lack rare-disease parametric recall while still benefiting from off-the-data-path citation and calibration gates.

### Table S8. Prospective end-to-end closed-loop pipeline validation on `OA-BTL`-rescued Top-10 discovery runs (`Block 5`, `Gemini 4 Carbon`, 440 live evaluations and 240 NCBI Entrez-verified citation slots)

| Run ID (Disease & Arm) | `OA-BTL` Rescued Candidates Entering Step 3 (Raw -> `OA-BTL` Rank) | Prospective T2 Slot-A Win Rate (`n=90`) | Prospective T2 Order-Reversal Flips (`n=45` pairs) | T2 Primacy Intercept $\hat{\gamma}_{\text{T2}} \pm \text{SE}$ | Rescued Candidates Advancing to Final `OA-BTL` Top-5 Portfolio | Step-6 Ungated Verified On-Topic Citations (`n=30` slots) | Step-6 Closed-Loop `Module 3a+3b` Verified On-Topic Citations (`n=30` slots) |
|---|---|---|---|---|---|---|---|
| `dAMD_blind_R1` | `M22` (`MTTP/APOB`, #12 -> #6) | 47/90 (52.2%) | 6/45 (13.3%) | +0.461 ± 0.493 | None (competed in Ranks 6–10) | 22/30 (73.3%; ungrounded 8/30) | 30/30 (100.0%; ungrounded 0/30) |
| `dAMD_retrieval_R1` | `M23` (`MERTK/GAS6`, #11 -> #7); `M20` (`PARP1`, #12 -> #10) | 43/90 (47.8%) | 4/45 (8.9%) | -0.456 ± 0.493 | `M23(MERTK/GAS6)` | 22/30 (73.3%; ungrounded 8/30) | 30/30 (100.0%; ungrounded 0/30) |
| `ALS_blind_R2` | `M26` (`MMP9/MMP2`, #13 -> #6); `M18` (`STING1`, #11 -> #9) | 46/90 (51.1%) | 7/45 (15.6%) | +0.179 ± 0.425 | `M18(STING1)` | 22/30 (73.3%; ungrounded 8/30) | 30/30 (100.0%; ungrounded 0/30) |
| `ALS_retrieval_R3` | `M29` (`CCS/ATP7A/SOD1`, #15 -> #10) | 48/90 (53.3%) | 7/45 (15.6%) | +0.657 ± 0.497 | None (competed in Ranks 6–10) | 22/30 (73.3%; ungrounded 8/30) | 30/30 (100.0%; ungrounded 0/30) |
| **Pooled (`4` Runs, `440` Evals)** | **6 rescued pathways (5 Bucket-3 + 1 Bucket-2; 0/6 in Unrectified)** | **184/360 (51.1%)** | **24/180 (13.3% -> 0.0% after `Module 1b`)** | **Raw ECE 0.2465 -> Gate ECE 0.1590 (Brier 0.2741 -> 0.2023); Top-5 NLI flags 0/20** | **2/6 (33.3%; vs 0/6 Unrectified)** | **88/120 (73.3%; ungrounded 32/120 [0 fake + 32 Trojan])** | **120/120 (100.0%; ungrounded 0/120; Fisher $p = 4.28 \times 10^{-11}$)** |

*Note*: Pre-handoff `Module 3a` epistemic gating achieved 100.0% citation safety (116/120 abstained [96.7%], 4/120 verified parametric PMIDs, and 0/120 emitted errors intercepted by deterministic Tier-1/Tier-2 v2 filtering before `Module 3b` NCBI Entrez Boolean handoff filled 116 slots with distinct, verified on-topic PubMed records).

*Out-of-loop orthogonal DeBERTa-v3 claim-support and live NCBI PublicationType audit (`n = 240` primary prospective slots plus `120` dossier-wide controls, evaluated on title-plus-abstract premises under the unified four-part conjunctive criterion: entity-anchored Tier-2 topical match, shared focal claim-token presence, $P_{\text{contra}} < 0.25$, and entailment ratio $P_{\text{entail}} / (P_{\text{entail}} + P_{\text{contra}}) \ge 0.50$; never accessed during retrieval):* Ungated parametric citations achieved `73.33%` (`88/120`) topical match (`73.33%` [`88/120`] primary research articles among verified topical slots) and `60.00%` (`72/120`) out-of-loop claim support (`56.67%` [`68/120`] at strict entailment ratio $\ge 0.70$); dossier-wide Boolean handoff achieved `100.0%` (`120/120`) topical match (`59.17%` [`71/120`] primary research articles and `40.83%` [`49/120`] reviews) and `50.83%` (`61/120` under unified focal-token check; `66/120` [`55.00%`] archived) slot-specific claim support; upgraded **Claim-Scoped Lexical Entrez Handoff** (`retmax=20` Tier A-D Boolean cascade collecting $\ge 12$ candidates after completing the active tier + lexical TF ranking with `+1.0` non-review bonus) achieved **`100.0%` (`120/120`) entity-anchored topical match** (**`80.0%` [`96/120`] primary non-review research articles and `20.0%` [`24/120`] peer-reviewed reviews**, cutting review reliance by more than half vs. dossier-wide queries) and lifted out-of-loop DeBERTa-v3 claim support to **`87.50%` (`105/120`, 20-dossier paired Wilcoxon signed-rank $p = 0.00037$, slot Fisher exact $p = 1.78 \times 10^{-6}$ vs. ungated; `81.67%` [`98/120`] at strict $\ge 0.70$, $p = 4.27 \times 10^{-5}$)** at zero additional LLM calls. Stage-4 post-neutralization `100.0%` (`180/180`) order consistency reflects deterministic algebraic symmetry of bidirectional discordant-pair neutralization (`0.5 : 0.5`).

### Table S9. External real-world citation and 60-compound human ARPE-19 phagocytosis functional audit of published Robin dAMD data (Ghareeb et al., *Nature* 2026)

**Part A. External Audit of Published Assay and Top-Dossier Citations (`41586_2026_10652_MOESM3_ESM.xlsx`, sheets 6–9; 524 total reference slots, 193 unique wild-type DOIs):**

| Published Robin Cohort | Literature Agent Configuration | Audited Citations / DOIs | Surface Existence / Author Validation | Residual Grounding Vulnerability Exposed by STAR-Audit |
|---|---|---|---|---|
| **Supp Table 9 (`Crow` Wild-Type Assay Proposals)** | Full-text `PaperQA2` (`Crow`) active | `86` ref slots (`82` DOI slots; `76` distinct DOIs) | **97.56%** (`80/82` slots; `74/76` distinct DOIs) Crossref-resolved | **51.16%** (`44/86`) carry embedded `PaperQA2` `"poor quality or predatory journal"` warnings |
| **Supp Table 9 (Ablated `o4-mini` Assay Proposals)** | No literature agent (parametric memory) | `127` ref slots | **53.54%** (`68/127`) valid | **46.46%** (`59/127`) nonexistent / fabricated assay references |
| **Supp Table 6 (Wild-Type Top-10 Drug Dossiers)** | `Crow` + `Falcon` full-text RAG active | `125` DOI slots (`123` distinct DOIs across `13` unique drugs; `6` shared with Supp Table 9 = `193` unique DOIs, `191/193` Crossref-resolved) | **100.0%** (`125/125`) Crossref-resolved | **28.00%** (`35/125`) lack direct ocular keywords in Crossref title/abstract; **38.46%** (`5/13`) dossiers mention unlinked clinical trials |
| **Supp Table 7 (`Falcon`-Ablated Top-10 Dossiers)** | Deep dossier search ablated | `98` ref slots | **48.98%** (`48/98`) verified | **51.02%** (`50/98`) failed author reference validation |
| **Supp Table 8 (`Crow`+`Falcon`-Ablated Top-10 Dossiers)** | All literature agents ablated | `92` ref slots | **51.09%** (`47/92`) verified | **48.91%** (`45/92`) failed author reference validation |

**Part B. External Wet-Lab Human ARPE-19 RPE Phagocytosis Functional Anchor (`Supp Table 5`, 60 Compound Labels Across 242 Test Wells + 7 DMSO Vehicle Wells = 249 Wells Normalized to DMSO = 1.0000):**

| Compound / Pathway Cohort | Pathway & Tournament Status | Wet-Lab Rank (of 60) | Normalized Phagocytosis MFI (Mean) | Functional Concordance Summary |
|---|---|---|---|---|
| **`Ripasudil`** (`ROCK` inhibitor) | Published *Nature* 2026 wet-lab lead (upregulates *ABCA1* on RNA-seq) | **Rank 1 / 60** | **1.5368x** (`p = 0.0038`) | Mechanistically converges on the *ABCA1* lipid-efflux axis rescued by `OA-BTL` |
| **`MFG-E8`** (`MFGE8` opsonin) | **OA-BTL Rescued *MERTK*/*ITGAV* Efferocytosis Axis** | **Rank 2 / 60** | **1.5160x** | Strict top-quartile active enhancer (`#2` overall across 60 compounds) |
| **`PROS1`** (Protein S) | **OA-BTL Rescued *MERTK* Efferocytosis Agonist** | **Rank 11 / 60** | **1.1502x** | Strict top-quartile active enhancer |
| **`GW3965`** (`LXR` agonist) | **OA-BTL Rescued *ABCA1* Cholesterol-Efflux Agonist** | **Rank 14 / 60** | **1.1120x** | Strict top-quartile active enhancer |
| **`T0901317`** (`LXR` agonist) | **OA-BTL Rescued *ABCA1* Cholesterol-Efflux Agonist** | **Rank 15 / 60** | **1.1060x** | Strict top-quartile active enhancer (`4/5 = 80.0%` in strict top quartile Ranks `1-15/60`, two-sided Fisher exact **$p = 0.0118$**) |
| **`GAS6`** (`MERTK` ligand) | **OA-BTL Rescued *MERTK* Efferocytosis Ligand** (prospective Top-5 winner) | **Rank 16 / 60** | **1.0995x** | Ranks `#16/60` (`5/5` rescued effectors in Ranks `2-16/60`, top `26.7%`, mean **1.1967x** vs. **1.0041x**, two-sided Mann-Whitney **$p = 0.0086$**) |
| **`TUDCA`** (Tauroursodeoxycholic acid) | Unadjusted Robin primary-sheet **Rank-1** candidate (`mean BTL = 0.3214`, second to `Rapamycin` `0.3455` across sheets) | **Rank 44 / 60** | **0.9545x** | Inactive below DMSO baseline (`Spearman rho = 0.3214, p = 0.4821` across tested Top-10 BTL scores) |
| **`Metformin`** (`index = 0`) | Unadjusted Robin **first-indexed (`index = 0`)** BTL Rank-6 candidate | **Rank 55 / 60** | **0.7672x** | Suppresses RPE phagocytosis (`bottom decile` despite early-index tournament survival) |

*Note on pathway-effector specificity, tournament overlap, and spelling-deduplicated 59-compound sensitivity:* Among the five tested effectors along the `OA-BTL`-rescued RPE efferocytosis (*MERTK* ligands `PROS1` and `GAS6` plus cooperative $\alpha_v\beta_5$-integrin opsonin `MFG-E8`) and LXR-*ABCA1* (`GW3965` and `T0901317`) axes, `MFG-E8` (BTL Rank 3) and `T0901317` (BTL Rank 5) also appeared in Robin's unadjusted Top 10, whereas `PROS1`, `GAS6`, and `GW3965` were missed. Restricting strictly to the four canonical *MERTK* and LXR-*ABCA1* receptor agonists (`PROS1`, `GAS6`, `GW3965`, and `T0901317`, excluding `MFG-E8`) yields mean **1.1169x** (two-sided Mann-Whitney **$p = 0.0386$** vs. the 55 non-effector controls, or **$p = 0.0498$** when `MFG-E8` is retained in the 56-compound comparator pool). Merging the published workbook's duplicate spelling entry (`trehalose` + `trehelose` -> `59` distinct compounds) preserves all primary conclusions (`5/5` rescued effectors Mann-Whitney **$p = 0.0094$**; `4` canonical agonists vs. `54` non-effector controls **$p = 0.0414$**, or **$p = 0.0534$** including `MFG-E8` in the remaining 55).
