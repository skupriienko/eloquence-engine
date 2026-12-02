"""Integration tests for pure-safe-Rust worker and zero-C-ABI invariant."""

from __future__ import annotations

from pathlib import Path

from eloquence_engine import run_eloquence_chain


def test_zero_unsafe_and_zero_c_abi_invariant() -> None:
    repo = Path(__file__).resolve().parents[2]
    if repo.name == "mutants":
        repo = repo.parent
    rs_files = list((repo / "rust" / "src").rglob("*.rs"))
    assert rs_files
    for sf in rs_files:
        txt = sf.read_text(encoding="utf-8")
        assert "#![forbid(unsafe_code)]" in txt
        for tok in ('extern "C"', "cdylib", "ctypes", "pyo3", "unsafe ", "unsafe{"):
            assert tok not in txt

    cargo_toml = (repo / "rust" / "Cargo.toml").read_text(encoding="utf-8")
    assert "cdylib" not in cargo_toml

    for pf in (repo / "src").rglob("*.py"):
        txt = pf.read_text(encoding="utf-8")
        assert "ctypes" not in txt
        assert "cdylib" not in txt


def test_end_to_end_chain_integration() -> None:
    memo = (
        "## Incident Decision\n\n"
        "In order to prevent duplicate charges, we moved webhook dispatch into the same "
        "database transaction. Duplicate events fell from 140/day to 0/day.\n\n"
        "Deploy the migration before Friday 12:00 UTC."
    )
    res = run_eloquence_chain(
        memo,
        audience="peer_colleague",
        intent="persuade_decide",
        usage_domain="engineering_it",
        target_surface="rfc_adr_memo",
        language="en",
    )
    assert res["audit"]["score"] >= 75.0
    assert res["receipt_sha256"]
