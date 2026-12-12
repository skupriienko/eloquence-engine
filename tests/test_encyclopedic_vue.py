"""Tests for encyclopedic_article Ukrainian rules and style registry integration in eloquence-engine."""

from __future__ import annotations

from eloquence_engine.auditor import audit_human_presentation
from eloquence_engine.polisher import polish_prose
from eloquence_engine.rules import audit_rhetorical_rules, select_applicable_rules
from eloquence_engine.taxonomy import TARGET_SURFACES


def test_encyclopedic_article_uk_rules_registered() -> None:
    assert "encyclopedic_article" in TARGET_SURFACES
    rules = select_applicable_rules(target_surface="encyclopedic_article", language="uk")
    rule_ids = {r["rule_id"] for r in rules}
    assert "URR-061" in rule_ids
    assert "URR-063" in rule_ids
    assert "URR-064" in rule_ids


def test_encyclopedic_article_uk_audit_and_polish() -> None:
    bad_uk = (
        "Варто зазначити, що у 1991-2024 роках він приймати участь у форумі "
        "та являється видатним діячем."
    )
    rep = audit_human_presentation(bad_uk, target_surface="encyclopedic_article", language="uk")
    assert rep["target_surface"] == "encyclopedic_article"
    assert rep["passed"] is False
    assert rep["score"] < 75.0

    r_audit = audit_rhetorical_rules(bad_uk, target_surface="encyclopedic_article", language="uk")
    assert r_audit["passed"] is False

    pol = polish_prose(bad_uk, language="uk", replace_jargon=True)
    assert "брати участь" in pol.text
    assert "є видатним" in pol.text
