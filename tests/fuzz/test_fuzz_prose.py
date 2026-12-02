"""Fuzz tests for malformed, empty, and multilingual prose inputs."""

from __future__ import annotations

import pytest

from eloquence_engine import audit_human_presentation, polish_prose
from eloquence_engine.rust_core import analyze_prose_fast


@pytest.mark.parametrize(
    "payload",
    [
        "",
        "   \n\n\t  ",
        "---\ntitle: Test\n---\n```python\ndelve\n```\n",
        "データベースの障害が復旧しました。",
        "مرحبا بكم في النظام الجديد. الأداء ممتاز.",
        "\x00\x01\x02",
    ],
)
def test_fuzz_analyze_and_audit(payload: str) -> None:
    metrics = analyze_prose_fast(payload)
    assert metrics["backend"] == "rust"
    polished = polish_prose(payload)
    assert isinstance(polished.text, str)
    report = audit_human_presentation(payload)
    assert 0.0 <= report["score"] <= 100.0


@pytest.mark.fuzz_long
def test_fuzz_long_passage() -> None:
    text = "Latency dropped from 420 ms to 19 ms. " * 200
    metrics = analyze_prose_fast(text)
    assert metrics["sentences"] == 200
