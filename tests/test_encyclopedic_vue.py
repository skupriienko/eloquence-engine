"""Tests for encyclopedic_article Ukrainian rules and style registry integration in eloquence-engine."""

from __future__ import annotations

from eloquence_engine.auditor import audit_human_presentation
from eloquence_engine.fsm import audit_rhetorical_fsm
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
    bad_uk = "Варто зазначити, що у 1991-2024 роках він приймати участь у форумі та являється видатним діячем."
    rep = audit_human_presentation(bad_uk, target_surface="encyclopedic_article", language="uk")
    assert rep["target_surface"] == "encyclopedic_article"
    assert rep["passed"] is False
    assert rep["score"] < 75.0

    r_audit = audit_rhetorical_rules(bad_uk, target_surface="encyclopedic_article", language="uk")
    assert r_audit["passed"] is False

    pol = polish_prose(bad_uk, language="uk", replace_jargon=True)
    assert "брати участь" in pol.text
    assert "є видатним" in pol.text


def test_encyclopedic_section_headed_modular_block_passes() -> None:
    section_block = (
        "== Конституційний статус ==\n\n"
        "У 1991 році було проголошено незалежність, а в 1996 році ухвалено Основний Закон. "
        "У 2004 та 2014 роках відбулися ключові конституційні зміни щодо розподілу повноважень.\n\n"
        "Конституційний суд — єдиний орган конституційної юрисдикції, що забезпечує верховенство права. "
        "Його рішення є остаточними й обов'язковими на всій території держави."
    )
    rules_rep = audit_rhetorical_rules(section_block, target_surface="encyclopedic_article", language="uk")
    assert rules_rep["passed"] is True, rules_rep["findings"]

    fsm_rep = audit_rhetorical_fsm(section_block, target_surface="encyclopedic_article")
    assert fsm_rep["laws"][0]["passed"] is True, fsm_rep["laws"]

    full_rep = audit_human_presentation(section_block, target_surface="encyclopedic_article", language="uk")
    assert full_rep["passed"] is True, full_rep["issues"]


def test_encyclopedic_full_headword_article_passes() -> None:
    headword_article = (
        "Боррель, Жозеп — іспанський та європейський політичний діяч, інженер і економіст, "
        "Верховний представник Європейського Союзу з питань закордонних справ у 2019–2024 роках.\n\n"
        "У 1991–1996 роках очолював міністерство громадських робіт, транспорту й охорони довкілля Іспанії. "
        "З 2004 до 2007 року обіймав посаду Президента Європейського парламенту."
    )
    rules_rep = audit_rhetorical_rules(headword_article, target_surface="encyclopedic_article", language="uk")
    assert rules_rep["passed"] is True, rules_rep["findings"]

    fsm_rep = audit_rhetorical_fsm(headword_article, target_surface="encyclopedic_article")
    assert fsm_rep["passed"] is True, fsm_rep["laws"]

    full_rep = audit_human_presentation(headword_article, target_surface="encyclopedic_article", language="uk")
    assert full_rep["passed"] is True, full_rep["issues"]


def test_encyclopedic_rhetorical_question_still_rejected() -> None:
    bad_question = (
        "== Вступ ==\n\n"
        "Чи знали ви, як влаштована термодинаміка?\n\n"
        "Це питання цікавить дослідників уже багато століть."
    )
    rules_rep = audit_rhetorical_rules(bad_question, target_surface="encyclopedic_article", language="uk")
    assert rules_rep["passed"] is False
    assert any(f["rule"] == "encyclopedic_missing_definition_lead" for f in rules_rep["findings"])
