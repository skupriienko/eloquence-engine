"""eloquence-engine v2.0.0: Universal Python + Rust C-ABI Human Presentation & Rhetoric Engine."""

from __future__ import annotations

from .auditor import audit_human_presentation
from .composer import compose_human_blueprint
from .locales import (
    LocalePack,
    detect_language,
    get_locale_pack,
    list_supported_locales,
    register_locale_pack,
)
from .polisher import PolishedResult, polish_prose
from .rust_bridge import analyze_prose_fast, backend_info, benchmark_backends
from .svg import render_scorecard_svg
from .taxonomy import get_taxonomy_catalog

__version__ = "2.0.0"

__all__ = [
    "LocalePack",
    "PolishedResult",
    "__version__",
    "analyze_prose_fast",
    "audit_human_presentation",
    "backend_info",
    "benchmark_backends",
    "compose_human_blueprint",
    "detect_language",
    "get_locale_pack",
    "get_taxonomy_catalog",
    "list_supported_locales",
    "polish_prose",
    "register_locale_pack",
    "render_scorecard_svg",
]
