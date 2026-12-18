"""eloquence-engine v2.5.0: Universal Python + Pure-Safe-Rust Human Presentation & Rhetoric Engine."""

from __future__ import annotations

from .auditor import (
    audit_human_presentation,
    audit_iso24495_plain_language,
    detect_narrative_conflict_hints,
)
from .composer import compose_human_blueprint
from .fsm import audit_rhetorical_fsm, fuzz_rhetorical_transitions
from .locales import (
    LocalePack,
    detect_language,
    get_locale_pack,
    list_supported_locales,
    register_locale_pack,
)
from .pipeline import run_eloquence_chain
from .polisher import PolishedResult, polish_prose
from .rules import (
    UNIVERSAL_RHETORICAL_RULES,
    RhetoricalRule,
    audit_rhetorical_rules,
    select_applicable_rules,
    verify_semantic_preservation,
)
from .rust_bridge import analyze_prose_fast, backend_info, benchmark_backends
from .ste100 import audit_ste100, resolve_ste100_policy
from .svg import render_scorecard_svg
from .taxonomy import get_taxonomy_catalog

__version__ = "2.5.0"
audit_eloquence = audit_human_presentation

__all__ = [
    "LocalePack",
    "PolishedResult",
    "RhetoricalRule",
    "UNIVERSAL_RHETORICAL_RULES",
    "__version__",
    "analyze_prose_fast",
    "audit_eloquence",
    "audit_human_presentation",
    "audit_iso24495_plain_language",
    "detect_narrative_conflict_hints",
    "audit_rhetorical_fsm",
    "audit_rhetorical_rules",
    "audit_ste100",
    "backend_info",
    "benchmark_backends",
    "compose_human_blueprint",
    "detect_language",
    "fuzz_rhetorical_transitions",
    "get_locale_pack",
    "get_taxonomy_catalog",
    "list_supported_locales",
    "polish_prose",
    "register_locale_pack",
    "render_scorecard_svg",
    "resolve_ste100_policy",
    "run_eloquence_chain",
    "select_applicable_rules",
    "verify_semantic_preservation",
]
