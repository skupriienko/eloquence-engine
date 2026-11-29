"""Context-aware Human Presentation & Rhetoric Blueprint Composer (`eloquence-engine v2.0.0`)."""

from __future__ import annotations

from typing import Any

from .locales import get_locale_pack
from .ste100 import resolve_ste100_policy
from .taxonomy import (
    AUDIENCE_ARCHETYPES,
    INTENT_GOALS,
    TARGET_SURFACES,
    USAGE_DOMAINS,
)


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
        "ste100_policy": ste100_policy,
        "recommended_canon": dom["default_canon"],
        "tone_and_stance": aud["tone"],
        "opening_hook_rule": aud["opening"],
        "throughline_rule": "Distill the single core message into <= 15 words before drafting body paragraphs.",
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
            "framing": "Evidence (observed metrics/facts) -> Mechanism (why it happened) -> Human Takeaway / Next Decision",
            "key_results_provided": list(key_results or []),
            "conclusions_provided": list(conclusions or []),
        },
        "quality_checklist": [
            "Open with hook, scene, or BLUF verdict matching audience relationship.",
            "State Evidence -> Mechanism -> Human Takeaway / Decision explicitly.",
            "Remove AI-slop throat-clearing, bureaucratic jargon, and monotone sentence streaks.",
            "Respect machine-only boundary (never rewrite JSON-RPC, Protobuf, SQL, or hashes).",
        ],
    }
