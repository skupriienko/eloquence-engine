"""Compatibility shim re-exporting eloquence_engine.rust_core symbols."""

from __future__ import annotations

from .rust_core import (
    _AI_SLOP_MARKERS,
    _BUREAUCRATIC_JARGON_MARKERS,
    analyze_prose_fast,
    backend_info,
    benchmark_backends,
    close_worker,
)

__all__ = [
    "_AI_SLOP_MARKERS",
    "_BUREAUCRATIC_JARGON_MARKERS",
    "analyze_prose_fast",
    "backend_info",
    "benchmark_backends",
    "close_worker",
]
