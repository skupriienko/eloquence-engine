"""Unit tests for eloquence-engine v2.5.0 ISO 24495 & narrative conflict features."""

from __future__ import annotations

import eloquence_engine
from eloquence_engine import (
    audit_human_presentation,
    audit_iso24495_plain_language,
    detect_narrative_conflict_hints,
)


def test_version_is_250() -> None:
    assert eloquence_engine.__version__ == "2.5.2"


def test_iso24495_plain_language_check() -> None:
    res = audit_iso24495_plain_language(
        "# Deployment Guide\n\nIf tests pass, deploy the release. Keep rollback steps ready."
    )
    assert res["standard"] == "ISO 24495-1:2023"
    assert res["passed"] is True
    assert res["has_headings"] is True
    assert res["has_conditional_markers"] is True


def test_narrative_conflict_hints() -> None:
    with_turn = detect_narrative_conflict_hints("We shipped on Friday, but the cache stalled. Therefore we added backpressure.")
    assert with_turn["has_conflict_turn"] is True
    assert with_turn["causal_turn_count"] >= 2

    audit = audit_human_presentation(
        "We shipped on Friday, but the cache stalled. Therefore we added backpressure.",
        target_surface="article",
    )
    assert "iso24495_plain_language" in audit
    assert "narrative_conflict_hints" in audit
