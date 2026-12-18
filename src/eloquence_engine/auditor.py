"""Rust-accelerated Human Presentation & Prose Quality Auditor (`eloquence-engine v2.1.0`)."""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from .locales import LocalePack, detect_language, get_locale_pack
from .rules import _mask_protected
from .rust_bridge import (
    _AI_SLOP_MARKERS,
    _BUREAUCRATIC_JARGON_MARKERS,
    analyze_prose_fast,
)
from .taxonomy import TARGET_SURFACES

_PASSIVE_EN_RE = re.compile(r"\b(?:is|are|was|were|been|being)\s+[a-z]+ed\b", re.IGNORECASE)
_IMPERSONAL_UK_RE = re.compile(r"\b[а-яіїєґ]{4,}(?:но|то)\b", re.IGNORECASE)
_CONTRASTIVE_SLOP_RES: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bnot\s+only\b[^.!?]{0,120}\bbut\s+also\b", re.IGNORECASE),
    re.compile(r"\bit(?:'s|\s+is)\s+not\s+about\b[^.!?]{0,100}\bit(?:'s|\s+is)\s+about\b", re.IGNORECASE),
    re.compile(r"\bце\s+не\s+просто\b[^.!?]{0,100}\bа\b", re.IGNORECASE),
)
_PARTICIPIAL_TAIL_RE = re.compile(
    r",\s*(?:underscoring|highlighting|showcasing|fostering|testifying)\b",
    re.IGNORECASE,
)


def _strip_frontmatter_and_code(text: str) -> str:
    """Return prose outside YAML frontmatter and fenced code blocks."""
    body = text
    if body.startswith("---\n"):
        idx = body.find("\n---\n", 4)
        if idx != -1:
            body = body[idx + 5 :]
    parts = body.split("```")
    return "\n".join(part for i, part in enumerate(parts) if i % 2 == 0)


def _count_phrase_hits(lowered: str, phrases: tuple[str, ...]) -> int:
    return sum(lowered.count(p.lower()) for p in phrases if p)


def _compute_structural_metrics(prose: str, metrics: dict[str, Any], eff_lang: str) -> tuple[float, int, int]:
    """Compute ARI readability, passive-voice hits, and structural AI-slop hits."""
    words = max(1, int(metrics.get("words", 0)))
    chars = int(metrics.get("chars", 0))
    sentences = max(1, int(metrics.get("sentences", 0)))
    ari_raw = 4.71 * (chars / words) + 0.5 * (words / sentences) - 21.43
    readability_ari = round(max(0.0, ari_raw), 2)

    passive_hits = len(_PASSIVE_EN_RE.findall(prose))
    if eff_lang == "uk":
        uk_impersonal = len(_IMPERSONAL_UK_RE.findall(prose))
        if uk_impersonal > 2:
            passive_hits += uk_impersonal - 2

    structural_hits = sum(len(pat.findall(prose)) for pat in _CONTRASTIVE_SLOP_RES)
    structural_hits += len(_PARTICIPIAL_TAIL_RE.findall(prose))
    em_dashes = int(metrics.get("em_dashes", 0))
    if em_dashes > max(3, words // 65):
        structural_hits += 1

    return readability_ari, passive_hits, structural_hits


def _collect_line_diagnostics(
    text: str,
    pack: LocalePack | None = None,
    protected: frozenset[str] = frozenset(),
) -> list[dict[str, Any]]:
    """Locate exact line numbers for AI-slop, bureaucratic jargon, and custom locale spans."""
    diags: list[dict[str, Any]] = []
    in_code = False
    in_frontmatter = False
    builtin_slop = {m.lower() for m in _AI_SLOP_MARKERS}
    builtin_jargon = {m.lower() for m in _BUREAUCRATIC_JARGON_MARKERS}
    extra_slop = tuple(p for p in (pack.ai_slop_phrases if pack else ()) if p.lower() not in builtin_slop)
    extra_jargon = tuple(p for p in (pack.jargon_phrases if pack else ()) if p.lower() not in builtin_jargon)

    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.lstrip()
        if lineno == 1 and stripped.startswith("---"):
            in_frontmatter = True
            continue
        if in_frontmatter:
            if stripped.startswith("---"):
                in_frontmatter = False
            continue
        if stripped.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        low = line.lower()
        for marker in (*_AI_SLOP_MARKERS, *extra_slop):
            if marker.lower() in protected:
                continue
            if marker.lower() in low:
                diags.append(
                    {
                        "line": lineno,
                        "rule": "ai_slop_detected",
                        "matched": marker,
                        "suggestion": "Remove filler phrase or replace with concrete fact.",
                    }
                )
        for marker in (*_BUREAUCRATIC_JARGON_MARKERS, *extra_jargon):
            if marker.lower() in protected:
                continue
            if marker.lower() in low:
                diags.append(
                    {
                        "line": lineno,
                        "rule": "bureaucratic_jargon",
                        "matched": marker,
                        "suggestion": "Replace with direct active verb.",
                    }
                )
    return diags[:25]


_STYLE_SCANNER: Callable[..., dict[str, Any]] | None = None


def register_style_scanner(scanner: Callable[..., dict[str, Any]] | None) -> None:
    """Register an external style-registry scanner callback for audit_human_presentation."""
    global _STYLE_SCANNER
    _STYLE_SCANNER = scanner


def _resolve_registry_path(explicit: str | None = None) -> str | None:
    if explicit:
        p = Path(explicit).expanduser()
        return str(p) if p.is_file() else None
    return None


def audit_human_presentation(
    text: str,
    *,
    target_surface: str = "ai_chat_response",
    audience: str = "peer_colleague",
    intent: str = "inform_explain",
    language: str = "auto",
    force_python: bool = False,
    protect_terms: Sequence[str] = (),
    style_registry_path: str | None = None,
    branch: str = "",
) -> dict[str, Any]:
    """Audit human-facing output for cadence, AI-slop, jargon, euphony, cognitive load, and surface budgets."""
    eff_surface = target_surface
    clean = (text or "").strip()
    scan_text = _mask_protected(clean, protect_terms) if protect_terms else clean
    eff_lang = detect_language(clean, hint=language)
    pack = get_locale_pack(eff_lang)
    metrics = dict(analyze_prose_fast(scan_text, force_python=force_python))
    surf = TARGET_SURFACES.get(eff_surface, TARGET_SURFACES["ai_chat_response"])
    protected = frozenset(t.strip().lower() for t in protect_terms if t and t.strip())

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
            "locale_slop_hits": 0,
            "readability_ari": 0.0,
            "passive_voice_hits": 0,
            "structural_slop_hits": 0,
            "metrics": metrics,
            "issues": [{"code": "empty_text", "severity": "critical", "detail": "No prose content found."}],
            "diagnostics": [],
        }

    prose_only = _strip_frontmatter_and_code(scan_text)
    lowered_prose = prose_only.lower()
    if protected:
        # Mask protected author/domain terms before counting AI-slop/jargon hits
        for term in protected:
            lowered_prose = lowered_prose.replace(term, " ")
        re_builtin_slop = _count_phrase_hits(
            lowered_prose,
            tuple(m for m in _AI_SLOP_MARKERS if m.lower() not in protected),
        )
        re_builtin_jargon = _count_phrase_hits(
            lowered_prose,
            tuple(m for m in _BUREAUCRATIC_JARGON_MARKERS if m.lower() not in protected),
        )
        metrics["ai_slop_hits"] = re_builtin_slop
        metrics["bureaucratic_jargon_hits"] = re_builtin_jargon
    builtin_slop = {m.lower() for m in _AI_SLOP_MARKERS}
    builtin_jargon = {m.lower() for m in _BUREAUCRATIC_JARGON_MARKERS}
    locale_slop_hits = _count_phrase_hits(
        lowered_prose,
        tuple(p for p in pack.ai_slop_phrases if p.lower() not in protected),
    )
    extra_locale_slop = _count_phrase_hits(
        lowered_prose,
        tuple(p for p in pack.ai_slop_phrases if p.lower() not in builtin_slop and p.lower() not in protected),
    )
    extra_locale_jargon = _count_phrase_hits(
        lowered_prose,
        tuple(p for p in pack.jargon_phrases if p.lower() not in builtin_jargon and p.lower() not in protected),
    )
    if extra_locale_slop > 0:
        metrics["ai_slop_hits"] = int(metrics["ai_slop_hits"]) + extra_locale_slop
    if extra_locale_jargon > 0:
        metrics["bureaucratic_jargon_hits"] = int(metrics["bureaucratic_jargon_hits"]) + extra_locale_jargon

    readability_ari, passive_voice_hits, structural_slop_hits = _compute_structural_metrics(
        prose_only, metrics, eff_lang
    )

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

    if structural_slop_hits > 0:
        score -= min(18.0, structural_slop_hits * 6.0)
        issues.append(
            {
                "code": "structural_slop_detected",
                "severity": "medium",
                "count": structural_slop_hits,
                "detail": "Remove contrastive AI templates, participial tail tacking, or em-dash saturation.",
            }
        )

    if passive_voice_hits > 2:
        score -= min(10.0, (passive_voice_hits - 2) * 3.0)
        issues.append(
            {
                "code": "excessive_passive_voice",
                "severity": "low",
                "count": passive_voice_hits,
                "detail": "Prefer active voice with named actors over passive chains.",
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
    registry_report: dict[str, Any] | None = None
    reg_path = _resolve_registry_path(style_registry_path)
    if reg_path is not None and _STYLE_SCANNER is not None:
        registry_report = _STYLE_SCANNER(
            prose_only,
            registry_path=reg_path,
            branch=branch,
            force_python=force_python,
        )
        if registry_report.get("violations"):
            issues.append(
                {
                    "code": "registry_antipattern_detected",
                    "severity": "high",
                    "count": len(registry_report["violations"]),
                    "detail": "Style registry antipatterns/calques detected; apply empirical Gold replacements.",
                }
            )
        if registry_report.get("typography_issues"):
            issues.append(
                {
                    "code": "encyclopedic_typography_issue",
                    "severity": "medium",
                    "count": len(registry_report["typography_issues"]),
                    "detail": "Fix encyclopedic typography (en-dash year ranges, em-dash, guillemets).",
                }
            )
        if registry_report.get("genitive_chains"):
            issues.append(
                {
                    "code": "encyclopedic_genitive_chain",
                    "severity": "medium",
                    "count": len(registry_report["genitive_chains"]),
                    "detail": "Break genitive noun chains (>= 4) with active finite verbs.",
                }
            )
        final_score = round(min(final_score, float(registry_report.get("score", final_score))), 1)

    has_blocking = any(it["severity"] in ("critical", "high") for it in issues)
    out: dict[str, Any] = {
        "passed": (not has_blocking) and final_score >= 75.0,
        "score": final_score,
        "target_surface": eff_surface,
        "audience": audience,
        "intent": intent,
        "language": eff_lang,
        "cognitive_load_index": cognitive_load,
        "conclusion_framing_ok": conclusion_ok,
        "locale_slop_hits": locale_slop_hits,
        "readability_ari": readability_ari,
        "passive_voice_hits": passive_voice_hits,
        "structural_slop_hits": structural_slop_hits,
        "metrics": metrics,
        "issues": issues,
        "diagnostics": _collect_line_diagnostics(clean, pack=pack, protected=protected),
    }
    out["iso24495_plain_language"] = audit_iso24495_plain_language(prose_only, language=eff_lang)
    out["narrative_conflict_hints"] = detect_narrative_conflict_hints(prose_only)
    if registry_report is not None:
        out["style_registry"] = registry_report
    return out


_ISO24495_CONDITION_RE = re.compile(
    r"\b(?:if|when|unless|provided that|якщо|коли|за умови)\b",
    re.IGNORECASE,
)
_NARRATIVE_CAUSAL_RE = re.compile(
    r"\b(?:but|however|therefore|yet|instead|suddenly|until|але|проте|однак|тому|раптом|доки)\b",
    re.IGNORECASE,
)


def audit_iso24495_plain_language(text: str, *, language: str = "en") -> dict[str, Any]:
    """Evaluate ISO 24495-1:2023 plain-language principles (Relevant, Findable, Understandable, Usable)."""
    clean = str(text or "").strip()
    words = re.findall(r"\w+", clean, flags=re.UNICODE)
    sentences = [s.strip() for s in re.split(r"[.!?]+", clean) if s.strip()]
    mean_words = round(len(words) / max(1, len(sentences)), 1)
    has_headings = bool(re.search(r"^#{1,3}\s+\S", clean, flags=re.MULTILINE))
    has_conditions = bool(_ISO24495_CONDITION_RE.search(clean))
    hints: list[str] = []
    if mean_words > 24.0:
        hints.append("Split long sentences (> 24 words mean) to improve ISO 24495 Understandable score.")
    if len(words) > 180 and not has_headings:
        hints.append("Add scannable headings for ISO 24495 Findable compliance.")
    return {
        "standard": "ISO 24495-1:2023",
        "language": language,
        "word_count": len(words),
        "sentence_count": len(sentences),
        "mean_sentence_words": mean_words,
        "has_headings": has_headings,
        "has_conditional_markers": has_conditions,
        "passed": mean_words <= 28.0,
        "hints": hints,
    }


def detect_narrative_conflict_hints(text: str) -> dict[str, Any]:
    """Detect causal turning-point markers ('but/therefore/але/тому') for storytelling dramaturgy."""
    clean = str(text or "").strip()
    matches = _NARRATIVE_CAUSAL_RE.findall(clean)
    return {
        "causal_turn_count": len(matches),
        "has_conflict_turn": len(matches) > 0,
        "hint": (
            "Causal/conflict turn markers detected."
            if matches
            else "Consider adding causal contrast ('but'/'therefore'/'але'/'тому') to sharpen scene turns."
        ),
    }
