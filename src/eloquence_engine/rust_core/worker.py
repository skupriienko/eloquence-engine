"""Persistent binary-framed stdio worker bridge for pure-safe-Rust eloquence-rs."""

from __future__ import annotations

import contextlib
import json
import shutil
import struct
import subprocess  # noqa: S404  # nosec B404
import sys
import threading
import time
import weakref
from pathlib import Path
from typing import IO, Any

from .fallback import _py_analyze_utf8

_HEADER = struct.Struct("<BI")


def _find_binary() -> Path | None:
    exe = ".exe" if sys.platform == "win32" else ""
    bin_name = f"eloquence-rs{exe}"
    here = Path(__file__).resolve()
    candidates = [
        here.parents[1] / bin_name,
        here.parents[3] / "rust" / "target" / "release" / bin_name,
        here.parents[3] / "rust" / "target" / "debug" / bin_name,
    ]
    if len(here.parents) > 4:
        candidates.append(here.parents[4] / "rust" / "target" / "release" / bin_name)
    for cand in candidates:
        if cand.is_file():
            return cand
    found = shutil.which(bin_name)
    return Path(found) if found else None


def _read_exact(stream: IO[bytes], n: int) -> bytes:
    chunk = stream.read(n)
    if len(chunk) == n:
        return chunk
    if not chunk:
        raise EOFError("eloquence-rs worker closed pipe")
    buf = bytearray(chunk)
    while len(buf) < n:
        part = stream.read(n - len(buf))
        if not part:
            raise EOFError("eloquence-rs worker closed pipe")
        buf.extend(part)
    return bytes(buf)


def _terminate_proc_safely(proc: subprocess.Popen[bytes] | None, *, force_kill: bool = False) -> None:
    """Close pipes, terminate/kill live worker, and wait to prevent FD or zombie leaks."""
    if proc is None:
        return
    for stream in (proc.stdin, proc.stdout):
        if stream is not None:
            with contextlib.suppress(BrokenPipeError, OSError):
                stream.close()
    if proc.poll() is None:
        try:
            if force_kill:
                proc.kill()
            else:
                proc.terminate()
            proc.wait(timeout=2.0)
        except (OSError, subprocess.SubprocessError):
            with contextlib.suppress(OSError, subprocess.SubprocessError):
                proc.kill()
                proc.wait(timeout=1.0)
    else:
        with contextlib.suppress(OSError, subprocess.SubprocessError):
            proc.wait(timeout=2.0)


def _terminate_proc_box(proc_box: list[subprocess.Popen[bytes] | None]) -> None:
    proc = proc_box[0]
    proc_box[0] = None
    _terminate_proc_safely(proc)


class _RustWorkerClient:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._bin_path = _find_binary()
        self._proc_box: list[subprocess.Popen[bytes] | None] = [None]
        self._finalizer = weakref.finalize(self, _terminate_proc_box, self._proc_box)

    @property
    def _proc(self) -> subprocess.Popen[bytes] | None:
        return self._proc_box[0]

    @_proc.setter
    def _proc(self, value: subprocess.Popen[bytes] | None) -> None:
        self._proc_box[0] = value

    @property
    def binary_path(self) -> Path | None:
        return self._bin_path

    def _ensure_proc(self) -> subprocess.Popen[bytes] | None:
        if self._bin_path is None:
            return None
        if self._proc is not None:
            if self._proc.poll() is None:
                return self._proc
            _terminate_proc_safely(self._proc)
            self._proc = None
        self._proc = subprocess.Popen(  # noqa: S603  # nosec B603
            [str(self._bin_path), "--worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
        )
        return self._proc

    def close(self) -> None:
        with self._lock:
            proc = self._proc
            if proc is not None:
                _terminate_proc_safely(proc)
                self._proc = None

    def kill(self) -> None:
        with self._lock:
            proc = self._proc
            if proc is not None:
                _terminate_proc_safely(proc, force_kill=True)
                self._proc = None

    def request(self, op: int, payload: bytes) -> bytes:
        with self._lock:
            for attempt in range(2):
                proc = self._ensure_proc()
                if proc is None or proc.stdin is None or proc.stdout is None:
                    raise RuntimeError("eloquence-rs binary not available")
                try:
                    frame = _HEADER.pack(op, len(payload)) + payload if payload else _HEADER.pack(op, 0)
                    proc.stdin.write(frame)
                    status, resp_len = _HEADER.unpack(_read_exact(proc.stdout, 5))
                    resp = _read_exact(proc.stdout, resp_len) if resp_len else b""
                    if status != 0:
                        raise RuntimeError(resp.decode("utf-8", errors="replace"))
                    return resp
                except (BrokenPipeError, EOFError, OSError):
                    _terminate_proc_safely(self._proc)
                    self._proc = None
                    if attempt == 1:
                        raise
            raise RuntimeError("eloquence-rs request failed")


_WORKER = _RustWorkerClient()


def close_worker() -> None:
    """Close the persistent eloquence-rs worker process."""
    _WORKER.close()


def backend_info() -> dict[str, Any]:
    """Return active pure-safe-Rust / Python backend metadata."""
    bin_path = _WORKER.binary_path
    available = bin_path is not None
    path_str = str(bin_path) if available and bin_path is not None else ""
    return {
        "available": available,
        "backend": "rust" if available else "python",
        "binary_path": path_str,
        "library_path": path_str,
    }


def analyze_prose_fast(text: str, *, force_python: bool = False) -> dict[str, Any]:
    """Analyze human-facing prose via pure-safe-Rust worker when available, else pure-Python."""
    if not force_python and _WORKER.binary_path is not None:
        raw = (text or "").encode("utf-8")
        resp = _WORKER.request(1, raw)
        return dict(json.loads(resp.decode("utf-8")))
    return _py_analyze_utf8(text or "")


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    """Compare pure-safe-Rust worker vs pure-Python latency on a representative multilingual passage."""
    sample = (
        "# Architectural Memo\n\n"
        "The payment worker dropped three webhooks during failover. "
        "We moved dispatch into the same PostgreSQL transaction. "
        "Latency fell from 420 ms to 19 ms.\n\n"
        "データベースの障害が復旧しました。遅延は低下しました。"
    ) * 6
    iters = max(1, int(iterations))

    t0 = time.perf_counter_ns()
    for _ in range(iters):
        analyze_prose_fast(sample, force_python=False)
    rs_us = (time.perf_counter_ns() - t0) / (1000.0 * iters)

    t1 = time.perf_counter_ns()
    for _ in range(iters):
        analyze_prose_fast(sample, force_python=True)
    py_us = (time.perf_counter_ns() - t1) / (1000.0 * iters)

    return {
        "iterations": iters,
        "rust_available": _WORKER.binary_path is not None,
        "rust_us": round(rs_us, 2),
        "python_us": round(py_us, 2),
        "speedup": round(py_us / max(rs_us, 0.01), 2),
    }
