"""Mutation-killing boundary tests for auditor, polisher, and ste100."""

from __future__ import annotations

from eloquence_engine import audit_human_presentation, audit_ste100, polish_prose


def test_mutation_polisher_protect_terms() -> None:
    src = "Certainly! We should leverage SynergyOS in order to scale. I hope this helps!"
    res = polish_prose(src, language="en", replace_jargon=True, protect_terms=("SynergyOS",))
    assert res.changed is True
    assert "SynergyOS" in res.text
    assert "Certainly!" not in res.text
    assert "I hope this helps!" not in res.text


def test_mutation_audit_pass_threshold() -> None:
    clean = "The worker dropped three webhooks. We added an idempotency key. Latency fell to 19 ms."
    report = audit_human_presentation(clean, target_surface="email")
    assert report["passed"] is True
    assert report["score"] >= 75.0


def test_mutation_ste100_non_english_guard() -> None:
    res = audit_ste100("Це технічний текст.", language="uk", enforce_context_gate=True)
    assert res["applicable"] is False
    assert res["mode"] == "disabled"
