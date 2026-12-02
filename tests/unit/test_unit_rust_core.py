"""Unit tests for eloquence_engine.rust_core and shim compatibility."""

from __future__ import annotations

from pathlib import Path

from eloquence_engine.rust_bridge import (
    _AI_SLOP_MARKERS,
    _BUREAUCRATIC_JARGON_MARKERS,
    analyze_prose_fast,
    backend_info,
    benchmark_backends,
)
from eloquence_engine.rust_core import close_worker


def test_rust_core_backend_and_shim_exports() -> None:
    info = backend_info()
    assert info["available"] is True
    assert info["backend"] == "rust"
    assert Path(info["binary_path"]).is_file()
    assert Path(info["library_path"]).is_file()
    assert "delve" in _AI_SLOP_MARKERS
    assert "leverage" in _BUREAUCRATIC_JARGON_MARKERS


def test_analyze_and_benchmark() -> None:
    close_worker()
    res = analyze_prose_fast("Latency fell from 420 ms to 19 ms.")
    assert res["backend"] == "rust"
    assert res["words"] == 8
    bench = benchmark_backends(iterations=3)
    assert bench["rust_available"] is True
    assert bench["iterations"] == 3
