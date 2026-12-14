"""
star_audit — Off-the-data-path auditing and zero-call mathematical rectification
for multi-agent LLM scientific discovery pipelines.
"""

from .core import (
    OABTLResult,
    build_claim_scoped_queries,
    compute_ece,
    extract_claim_focal_tokens,
    fit_oabtl,
    harvest_cot_srad,
    neutralize_bidirectional_verdicts,
    proposition1_are_50_50,
    selective_platt_gate,
    speech_act_polarity_is_benign,
    verify_and_fill_citations,
)

__version__ = "1.0.1"
__all__ = [
    "OABTLResult",
    "build_claim_scoped_queries",
    "compute_ece",
    "extract_claim_focal_tokens",
    "fit_oabtl",
    "harvest_cot_srad",
    "neutralize_bidirectional_verdicts",
    "proposition1_are_50_50",
    "selective_platt_gate",
    "speech_act_polarity_is_benign",
    "verify_and_fill_citations",
]
