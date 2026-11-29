"""Rust-accelerated Human Presentation & Prose Quality Auditor (`eloquence-engine v2.0.0`)."""

from __future__ import annotations

from typing import Any

from .locales import detect_language
from .rust_bridge import (
    _AI_SLOP_MARKERS,
    _BUREAUCRATIC_JARGON_MARKERS,
    analyze_prose_fast,
)
from .taxonomy import TARGET_SURFACES


def _collect_line_diagnostics(text: str) -> list[dict[str, Any]]:
    """Locate exact line numbers for AI-slop and bureaucratic jargon spans."""
    diags: list[dict[str, Any]] = []
    in_code = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        low = line.lower()
        for marker in _AI_SLOP_MARKERS:
            if marker in low:
                diags.append(
                    {
                        "line": lineno,
                        "rule": "ai_slop_detected",
                        "matched": marker,
                        "suggestion": "Remove filler phrase or replace with concrete fact.",
                    }
                )
        for marker in _BUREAUCRATIC_JARGON_MARKERS:
            if marker in low:
                diags.append(
                    {
                        "line": lineno,
                        "rule": "bureaucratic_jargon",
                        "matched": marker,
                        "suggestion": "Replace with direct active verb.",
                    }
                )
    return diags[:25]


def audit_human_presentation(
    text: str,
    *,
    target_surface: str = "ai_chat_response",
    audience: str = "peer_colleague",
    intent: str = "inform_explain",
    language: str = "auto",
    force_python: bool = False,
) -> dict[str, Any]:
    """Audit human-facing output for cadence, AI-slop, jargon, euphony, cognitive load, and surface budgets."""
    clean = (text or "").strip()
    eff_lang = detect_language(clean, hint=language)
    metrics = analyze_prose_fast(clean, force_python=force_python)
    surf = TARGET_SURFACES.get(target_surface, TARGET_SURFACES["ai_chat_response"])

    issues: list[dict[str, Any]] = []
    score = 100.0

    if not clean or metrics["words"] == 0:
        return {
            "passed": False,
            "score": 0.0,
            "target_surface": target_surface,
            "audience": audience,
            "intent": intent,
            "language": eff_lang,
            "cognitive_load_index": 0.0,
            "conclusion_framing_ok": False,
            "metrics": metrics,
            "issues": [{"code": "empty_text", "severity": "critical", "detail": "No prose content found."}],
            "diagnostics": [],
        }

    if metrics["ai_slop_hits"] > 0:
        score -= min(40.0, metrics["ai_slop_hits"] * 12.0)
        issues.append(
            {
                "code": "ai_slop_detected",
                "severity": "high",
                "count": metrics["ai_slop_hits"],
                "detail": "Remove throat-clearing openers, contrastive pivots, or banned filler.",
            }
        )

    if metrics["bureaucratic_jargon_hits"] > 0:
        score -= min(30.0, metrics["bureaucratic_jargon_hits"] * 10.0)
        issues.append(
            {
                "code": "bureaucratic_jargon",
                "severity": "high",
                "count": metrics["bureaucratic_jargon_hits"],
                "detail": "Replace bureaucratic calques/copulas with natural active verbs.",
            }
        )

    if metrics["euphony_clashes"] > 0:
        score -= min(15.0, metrics["euphony_clashes"] * 5.0)
        issues.append(
            {
                "code": "euphony_clash",
                "severity": "medium",
                "count": metrics["euphony_clashes"],
                "detail": "Fix adjacent word repetitions or phonotactic hiatus/cluster clashes.",
            }
        )

    if metrics["sentences"] >= 5 and metrics["sentence_words_stddev"] < float(surf["min_sigma"]):
        score -= 10.0
        issues.append(
            {
                "code": "low_cadence_burstiness",
                "severity": "medium",
                "detail": f"Sentence stddev {metrics['sentence_words_stddev']} < target {surf['min_sigma']}. Vary sentence lengths.",
            }
        )

    if metrics["long_paragraphs"] > 0:
        score -= min(12.0, metrics["long_paragraphs"] * 6.0)
        issues.append(
            {
                "code": "wall_of_text_paragraph",
                "severity": "medium",
                "count": metrics["long_paragraphs"],
                "detail": "Split paragraphs exceeding 95 words for human scannability.",
            }
        )

    if metrics["heading_jumps"] > 0:
        score -= 8.0
        issues.append(
            {
                "code": "heading_hierarchy_jump",
                "severity": "low",
                "count": metrics["heading_jumps"],
                "detail": "Fix skipped Markdown heading levels (e.g., H1 -> H3).",
            }
        )

    if metrics["words"] > int(surf["max_words"]) * 1.5:
        score -= 8.0
        issues.append(
            {
                "code": "surface_length_overflow",
                "severity": "medium",
                "detail": f"Word count {metrics['words']} significantly exceeds {target_surface} target ({surf['max_words']}).",
            }
        )

    cognitive_load = round(
        min(
            100.0,
            (metrics["sentence_words_mean"] * 1.8)
            + (metrics["long_paragraphs"] * 15.0)
            + (metrics["abstract_noun_hits"] * 1.5),
        ),
        1,
    )
    conclusion_ok = metrics["first_sentence_words"] <= 30 and metrics["ai_slop_hits"] == 0
    final_score = round(max(0.0, score), 1)
    has_blocking = any(it["severity"] in ("critical", "high") for it in issues)
    return {
        "passed": (not has_blocking) and final_score >= 75.0,
        "score": final_score,
        "target_surface": target_surface,
        "audience": audience,
        "intent": intent,
        "language": eff_lang,
        "cognitive_load_index": cognitive_load,
        "conclusion_framing_ok": conclusion_ok,
        "metrics": metrics,
        "issues": issues,
        "diagnostics": _collect_line_diagnostics(clean),
    }
