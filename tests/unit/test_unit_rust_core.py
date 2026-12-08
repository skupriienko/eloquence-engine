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


def test_worker_gc_and_mcp_2026_and_line_guard() -> None:
    import gc
    import io
    import json
    import weakref

    from eloquence_engine.mcp_server import _MAX_LINE_BYTES, run_stdio_server
    from eloquence_engine.rust_core.worker import _RustWorkerClient

    client = _RustWorkerClient()
    ref = weakref.ref(client)
    assert client.request(1, b"Hello world.")
    del client
    gc.collect()
    assert ref() is None

    oversized = "a" * (_MAX_LINE_BYTES + 10)
    init_req = json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2026-07-28"}}
    )
    inp = io.StringIO(f"{oversized}\n{init_req}\n")
    out = io.StringIO()
    run_stdio_server(stdin=inp, stdout=out)
    resps = [json.loads(line) for line in out.getvalue().splitlines() if line.strip()]
    assert len(resps) == 2
    assert resps[0]["error"]["code"] == -32600
    assert resps[1]["result"]["protocolVersion"] == "2026-07-28"
