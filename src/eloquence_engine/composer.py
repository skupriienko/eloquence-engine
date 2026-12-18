"""Context-aware Human Presentation & Rhetoric Blueprint Composer (`eloquence-engine v2.0.0`)."""

from __future__ import annotations

from typing import Any

from .locales import get_locale_pack
from .rules import select_applicable_rules
from .ste100 import resolve_ste100_policy
from .taxonomy import (
    AUDIENCE_ARCHETYPES,
    INTENT_GOALS,
    TARGET_SURFACES,
    USAGE_DOMAINS,
)


def _recommend_specialist_profile(
    *,
    target_surface: str,
    usage_domain: str,
    audience: str,
    intent: str,
    language: str,
    ste100_policy: dict[str, Any],
) -> str:
    """Resolve the narrow specialist prose profile for the 7-axis context."""
    if target_surface == "encyclopedic_article":
        return "encyclopedic_entry"
    if usage_domain == "science_encyclopedia" or target_surface == "research" or audience == "scientific_reviewer":
        return "scientific_manuscript"
    if ste100_policy.get("applicable"):
        return "ste100_procedural" if ste100_policy.get("mode") == "procedural" else "ste100_descriptive"
    if target_surface in {"executive_brief", "rfc_adr_memo"} or audience == "executive_board":
        return "executive_memo"
    if (
        target_surface in {"website", "github_readme", "email"}
        and audience in {"client_stakeholder", "general_web_reader"}
        and intent == "persuade_decide"
    ):
        return "persuasive_copy"
    if intent == "inspire_storytell" or (
        usage_domain == "public_media" and target_surface in {"article", "book", "social_media_post"}
    ):
        return "voice_ghostwriter"
    if language == "uk":
        return "ukrainian_euphony"
    return "living_rhetoric"


def compose_human_blueprint(
    *,
    audience: str = "peer_colleague",
    intent: str = "inform_explain",
    usage_domain: str = "engineering_it",
    target_surface: str = "ai_chat_response",
    task_mode: str = "write",
    language: str = "auto",
    key_results: list[str] | None = None,
    conclusions: list[str] | None = None,
) -> dict[str, Any]:
    """Build a deterministic human-presentation blueprint across all 7 eloquence axes."""
    aud = AUDIENCE_ARCHETYPES.get(audience, AUDIENCE_ARCHETYPES["peer_colleague"])
    dom = USAGE_DOMAINS.get(usage_domain, USAGE_DOMAINS["engineering_it"])
    surf = TARGET_SURFACES.get(target_surface, TARGET_SURFACES["ai_chat_response"])
    goal_desc = INTENT_GOALS.get(intent, INTENT_GOALS["inform_explain"])

    eff_lang = "en" if language in ("", "auto") else language.strip().lower()
    locale = get_locale_pack(eff_lang)
    eff_domain = usage_domain if usage_domain in USAGE_DOMAINS else "engineering_it"
    eff_aud = audience if audience in AUDIENCE_ARCHETYPES else "peer_colleague"
    eff_intent = intent if intent in INTENT_GOALS else "inform_explain"
    eff_surface = target_surface if target_surface in TARGET_SURFACES else "ai_chat_response"
    ste100_policy = resolve_ste100_policy(
        target_surface=eff_surface,
        usage_domain=eff_domain,
        audience=eff_aud,
        intent=eff_intent,
        language=locale.code,
    )
    applicable_rules = select_applicable_rules(
        target_surface=eff_surface,
        audience=eff_aud,
        intent=eff_intent,
        usage_domain=eff_domain,
        language=locale.code,
    )
    specialist_profile = _recommend_specialist_profile(
        target_surface=eff_surface,
        usage_domain=eff_domain,
        audience=eff_aud,
        intent=eff_intent,
        language=locale.code,
        ste100_policy=ste100_policy,
    )

    is_encyclopedic = eff_surface == "encyclopedic_article"
    opening_rule = (
        "Open directly with a formal Genus + Differentia definition ([Headword] — [genus], [differentia]); "
        "zero narrative hooks, rhetorical questions, or first-person pronouns."
        if is_encyclopedic
        else aud["opening"]
    )
    throughline_rule = (
        "Synthesize verified chronology, institutional facts, and primary/secondary sources neutrally without editorializing."
        if is_encyclopedic
        else "Distill the single core message into <= 15 words before drafting body paragraphs."
    )
    framing_rule = (
        "Definition (Genus + Differentia) -> Chronological / Thematic Synthesis -> Verified Bibliography"
        if is_encyclopedic
        else "Evidence (observed metrics/facts) -> Mechanism (why it happened) -> Human Takeaway / Next Decision"
    )
    checklist = (
        [
            "Open with an exact Genus + Differentia definition; never use hooks or 1st/2nd-person pronouns.",
            "Replace evaluative adjectives and verbless copulas with verified facts and active finite verbs.",
            "Remove AI-slop throat-clearing, bureaucratic jargon, and phonotactic euphony clashes.",
            "Verify every date, number, negation, and bibliographic entry against primary sources.",
        ]
        if is_encyclopedic
        else [
            "Open with hook, scene, or BLUF verdict matching audience relationship.",
            "State Evidence -> Mechanism -> Human Takeaway / Decision explicitly.",
            "Remove AI-slop throat-clearing, bureaucratic jargon, and monotone sentence streaks.",
            "Respect machine-only boundary (never rewrite JSON-RPC, Protobuf, SQL, or hashes).",
        ]
    )

    return {
        "passed": True,
        "context": {
            "usage_domain": eff_domain,
            "audience": eff_aud,
            "intent": eff_intent,
            "target_surface": eff_surface,
            "task_mode": task_mode,
            "language": locale.code,
            "script": locale.script,
        },
        "recommended_specialist_profile": specialist_profile,
        "ste100_policy": ste100_policy,
        "applicable_rules": applicable_rules[:8],
        "recommended_canon": dom["default_canon"],
        "tone_and_stance": (
            "Neutral, impersonal third-person reference authority; zero panegyrics or filler."
            if is_encyclopedic
            else aud["tone"]
        ),
        "opening_hook_rule": opening_rule,
        "throughline_rule": throughline_rule,
        "intent_contract": goal_desc,
        "locale_guidance": locale.guidance,
        "formatting_ergonomics": {
            "layout_pattern": surf["layout"],
            "max_words_budget": surf["max_words"],
            "min_cadence_sigma": surf["min_sigma"],
            "table_vs_prose": "Use Markdown tables for >= 3 parallel attributes/trade-offs; use flowing prose for causality.",
            "whitespace_rule": "Cap narrative paragraphs at 3-5 sentences (<= 95 words); isolate key numbers and decisions.",
        },
        "results_conclusions_rule": {
            "framing": framing_rule,
            "key_results_provided": list(key_results or []),
            "conclusions_provided": list(conclusions or []),
        },
        "quality_checklist": checklist,
    }
