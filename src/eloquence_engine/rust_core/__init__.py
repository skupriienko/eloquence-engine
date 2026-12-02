"""Pure-safe-Rust worker bridge and pure-Python fallback for eloquence-engine."""

from __future__ import annotations

from .fallback import (
    _AI_SLOP_MARKERS,
    _BUREAUCRATIC_JARGON_MARKERS,
    _py_analyze_utf8,
)
from .worker import (
    analyze_prose_fast,
    backend_info,
    benchmark_backends,
    close_worker,
)

__all__ = [
    "_AI_SLOP_MARKERS",
    "_BUREAUCRATIC_JARGON_MARKERS",
    "_py_analyze_utf8",
    "analyze_prose_fast",
    "backend_info",
    "benchmark_backends",
    "close_worker",
]
