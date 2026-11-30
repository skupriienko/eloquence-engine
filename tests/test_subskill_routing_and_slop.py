"""TDD tests for specialist profile routing, protect_terms, and multilingual AI-slop markers."""

from __future__ import annotations

from eloquence_engine import (
    audit_human_presentation,
    compose_human_blueprint,
    get_locale_pack,
)


def test_compose_human_blueprint_includes_specialist_profile_and_ste100_policy() -> None:
    runbook_bp = compose_human_blueprint(
        audience="peer_colleague",
        intent="instruct_guide",
        usage_domain="engineering_it",
        target_surface="docs_runbook",
        language="en",
    )
    assert runbook_bp["recommended_specialist_profile"] == "ste100_procedural"
    assert runbook_bp["ste100_policy"]["applicable"] is True

    sci_bp = compose_human_blueprint(
        audience="scientific_reviewer",
        intent="synthesise_research",
        usage_domain="science_encyclopedia",
        target_surface="research",
        language="en",
    )
    assert sci_bp["recommended_specialist_profile"] == "scientific_manuscript"
    assert sci_bp["ste100_policy"]["applicable"] is False

    exec_bp = compose_human_blueprint(
        audience="executive_board",
        intent="persuade_decide",
        usage_domain="executive_business",
        target_surface="executive_brief",
        language="en",
    )
    assert exec_bp["recommended_specialist_profile"] == "executive_memo"

    ghost_bp = compose_human_blueprint(
        audience="general_web_reader",
        intent="inspire_storytell",
        usage_domain="public_media",
        target_surface="article",
        language="en",
    )
    assert ghost_bp["recommended_specialist_profile"] == "voice_ghostwriter"


def test_audit_catches_faux_insight_and_respects_protect_terms() -> None:
    faux = (
        "Here's the thing: moving dispatch into PostgreSQL fixed the outage. "
        "Let that sink in. Full stop."
    )
    res = audit_human_presentation(faux, target_surface="article", language="en")
    assert res["metrics"]["ai_slop_hits"] >= 1 or res["locale_slop_hits"] >= 1

    text_with_term = "Our seamless failover cut p99 latency from 420 ms to 19 ms during peak load."
    res_protected = audit_human_presentation(
        text_with_term,
        target_surface="rfc_adr_memo",
        language="en",
        protect_terms=("seamless",),
    )
    assert res_protected["locale_slop_hits"] == 0
    assert not any(d.get("matched", "").lower() == "seamless" for d in res_protected["diagnostics"])


def test_multilingual_locale_packs_contain_native_slop_markers() -> None:
    de_pack = get_locale_pack("de")
    assert any("es ist wichtig zu beachten" in p.lower() for p in de_pack.ai_slop_phrases)

    fr_pack = get_locale_pack("fr")
    assert any("il convient de noter" in p.lower() for p in fr_pack.ai_slop_phrases)

    zh_pack = get_locale_pack("zh")
    assert len(zh_pack.ai_slop_phrases) >= 3

    ja_pack = get_locale_pack("ja")
    assert len(ja_pack.ai_slop_phrases) >= 2
