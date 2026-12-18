"""ASD-STE100 Issue 9 Controlled Technical English Verifier (`eloquence-engine v2.1.0`)."""

from __future__ import annotations

import re
from typing import Any

from .locales import detect_language

_STE100_REPLACEMENTS: dict[str, str] = {
    "utilize": "use",
    "commence": "start",
    "terminate": "stop",
    "facilitate": "help",
    "demonstrate": "show",
    "sufficient": "enough",
    "subsequently": "later",
    "prior to": "before",
    "in order to": "to",
    "modify": "change",
    "obtain": "get",
    "require": "need",
    "endeavor": "try",
    "approximately": "about",
    "accomplish": "do",
    "additional": "more",
    "initiate": "start",
    "verify": "check",
    "via": "by",
    "leverage": "use",
    "seamless": "smooth",
    "delve": "examine",
    "purchase": "buy",
    "assist": "help",
    "locate": "find",
    "inform": "tell",
    "select": "choose",
    "ensure": "make sure",
    "attempt": "try",
    "indicate": "show",
    "provide": "give",
    "remain": "stay",
    "retain": "keep",
    "cease": "stop",
    "observe": "see",
    "eliminate": "remove",
    "construct": "build",
    "connect": "join",
    "disconnect": "remove",
    "transmit": "send",
    "receive": "get",
    "display": "show",
    "perform": "do",
    "execute": "do",
    "implement": "use",
    "configure": "set",
    "initialize": "start",
    "final": "last",
    "initial": "first",
    "maximum": "most",
    "minimum": "least",
}

_STE_PATTERNS: tuple[tuple[str, re.Pattern[str], str], ...] = tuple(
    (
        term,
        re.compile(rf"\b{re.escape(term)}\b", re.IGNORECASE),
        repl,
    )
    for term, repl in _STE100_REPLACEMENTS.items()
)

_PASSIVE_RE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+([a-z]+ed)\b", re.IGNORECASE)
_NON_PARTICIPLES: frozenset[str] = frozenset(
    {
        "red",
        "bed",
        "led",
        "shed",
        "wed",
        "fed",
        "speed",
        "steed",
        "weed",
        "seed",
        "bleed",
        "breed",
        "need",
    }
)
_CONTRACTION_RE = re.compile(
    r"\b(?:don't|can't|won't|isn't|aren't|doesn't|didn't|couldn't|wouldn't|shouldn't|it's|we're|they're|you're)\b",
    re.IGNORECASE,
)
_NOUN_CLUSTER_RE = re.compile(
    r"\b(?:[a-z]+(?:tion|ment|ness|ity|ing|ure|sis)|system|configuration|validation|verification|"
    r"pipeline|module|service|controller|manager|handler|adapter|engine|cluster|database|network|protocol)"
    r"(?:\s+(?:[a-z]+(?:tion|ment|ness|ity|ing|ure|sis)|system|configuration|validation|verification|"
    r"pipeline|module|service|controller|manager|handler|adapter|engine|cluster|database|network|protocol)){3,}\b",
    re.IGNORECASE,
)
_BULLET_PREFIX_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+(.+)$")
_MULTI_ACTION_RE = re.compile(
    r"(?:,\s*then\b|;\s+|\band\s+(?:check|open|close|record|run|set|start|stop|verify)\b)", re.IGNORECASE
)


def _strip_frontmatter_and_fences(text: str) -> list[tuple[int, str]]:
    """Return `(line_number, line_text)` pairs outside YAML frontmatter and fenced code blocks."""
    lines = (text or "").splitlines()
    out: list[tuple[int, str]] = []
    in_frontmatter = False
    in_code = False
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if idx == 1 and stripped.startswith("---"):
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
        out.append((idx, line))
    return out


_NON_STE_SURFACES: frozenset[str] = frozenset(
    {
        "speech",
        "presentation",
        "book",
        "article",
        "social_media_post",
        "personal_note",
        "email",
        "slack_messengers",
        "website",
        "legal_forensic_brief",
        "executive_brief",
        "encyclopedic_article",
    }
)
_NON_STE_AUDIENCES: frozenset[str] = frozenset(
    {"close_friend", "conference_audience", "general_web_reader", "scientific_reviewer"}
)
_NON_STE_INTENTS: frozenset[str] = frozenset({"inspire_storytell", "negotiate_align", "defend_rebut"})
_NON_STE_DOMAINS: frozenset[str] = frozenset({"public_media", "personal_mentorship", "negotiation_conflict"})
_STE_DESCRIPTIVE_SURFACES: frozenset[str] = frozenset({"rfc_adr_memo", "github_readme", "research", "ai_chat_response"})
_STE_DESCRIPTIVE_DOMAINS: frozenset[str] = frozenset({"engineering_it", "science_encyclopedia", "pedagogy_training"})
_STE_DESCRIPTIVE_INTENTS: frozenset[str] = frozenset(
    {"inform_explain", "persuade_decide", "review_critique", "synthesise_research"}
)


def resolve_ste100_policy(
    *,
    target_surface: str = "docs_runbook",
    usage_domain: str = "engineering_it",
    audience: str = "peer_colleague",
    intent: str = "instruct_guide",
    language: str = "en",
) -> dict[str, Any]:
    """Resolve whether ASD-STE100 applies for the given 7-axis presentation context."""
    eff_lang = (language or "en").strip().lower()
    if eff_lang not in {"en", "auto"}:
        return {
            "applicable": False,
            "mode": "disabled",
            "tier": "disabled",
            "reason": f"ASD-STE100 applies exclusively to English technical prose (got language={eff_lang!r}).",
        }

    if (
        target_surface in _NON_STE_SURFACES
        or audience in _NON_STE_AUDIENCES
        or intent in _NON_STE_INTENTS
        or usage_domain in _NON_STE_DOMAINS
    ):
        return {
            "applicable": False,
            "mode": "disabled",
            "tier": "disabled",
            "reason": (
                "Rhetorical, narrative, interpersonal, or executive storytelling context requires living "
                "cadence and imagery rather than STE-100 restriction."
            ),
        }

    if target_surface == "docs_runbook" or (usage_domain == "engineering_it" and intent == "instruct_guide"):
        return {
            "applicable": True,
            "mode": "procedural",
            "tier": "strict_procedural",
            "hedges_are_content": "Preserve epistemic hedges (can/may/might); never upgrade uncertainty into fact.",
            "reason": "Operational runbook or step-by-step engineering procedure requires unambiguous ASD-STE100 procedural syntax.",
        }

    if (
        target_surface in _STE_DESCRIPTIVE_SURFACES
        and usage_domain in _STE_DESCRIPTIVE_DOMAINS
        and intent in _STE_DESCRIPTIVE_INTENTS
    ):
        return {
            "applicable": True,
            "mode": "descriptive",
            "tier": "ste_flavored_descriptive",
            "hedges_are_content": "Preserve epistemic hedges (can/may/might); never upgrade uncertainty into fact.",
            "reason": (
                "Technical specification, RFC/ADR, or reference context benefits from STE-100 "
                "descriptive clarity (<=25 words, active voice, <=3-noun clusters)."
            ),
        }

    return {
        "applicable": False,
        "mode": "disabled",
        "tier": "disabled",
        "reason": "Context outside technical STE-100 scope.",
    }


def audit_ste100(
    text: str,
    *,
    mode: str = "auto",
    target_surface: str = "docs_runbook",
    usage_domain: str = "engineering_it",
    audience: str = "peer_colleague",
    intent: str = "instruct_guide",
    language: str = "auto",
    enforce_context_gate: bool = False,
) -> dict[str, Any]:
    """Audit English technical prose against ASD-STE100 Issue 9 rules with optional 7-axis context gating."""
    eff_lang = detect_language(text or "", hint=language)
    policy: dict[str, Any] | None = None

    if enforce_context_gate or mode == "auto":
        policy = resolve_ste100_policy(
            target_surface=target_surface,
            usage_domain=usage_domain,
            audience=audience,
            intent=intent,
            language=eff_lang,
        )
        if not policy["applicable"]:
            return {
                "passed": True,
                "applicable": False,
                "skipped": True,
                "score": 100.0,
                "mode": "disabled",
                "language": eff_lang,
                "policy": policy,
                "max_sentence_words": 0,
                "violations": [],
                "approved_replacements": [],
            }
        eff_mode = str(policy["mode"])
    else:
        if mode not in {"procedural", "descriptive"}:
            raise ValueError(f"Invalid STE-100 mode {mode!r}; expected 'procedural', 'descriptive', or 'auto'.")
        eff_mode = mode

    word_limit = 20 if eff_mode == "procedural" else 25
    prose_lines = _strip_frontmatter_and_fences(text)
    prose_text = "\n".join(line for _, line in prose_lines)

    violations: list[dict[str, Any]] = []
    replacements: list[dict[str, Any]] = []
    seen_replacements: set[tuple[str, int]] = set()

    for lineno, line in prose_lines:
        for term, pat, repl in _STE_PATTERNS:
            if pat.search(line):
                violations.append(
                    {
                        "line": lineno,
                        "rule": "unapproved_word",
                        "matched": term,
                        "suggestion": f"Use approved STE word '{repl}'.",
                    }
                )
                key = (term, lineno)
                if key not in seen_replacements:
                    seen_replacements.add(key)
                    replacements.append({"unapproved": term, "approved": repl, "line": lineno})

        for m in _PASSIVE_RE.finditer(line):
            if m.group(1).lower() in _NON_PARTICIPLES:
                continue
            violations.append(
                {
                    "line": lineno,
                    "rule": "passive_voice",
                    "matched": m.group(0),
                    "suggestion": "Use active voice with a named actor.",
                }
            )

        for m in _CONTRACTION_RE.finditer(line):
            violations.append(
                {
                    "line": lineno,
                    "rule": "contraction",
                    "matched": m.group(0),
                    "suggestion": "Write out full words; do not use contractions.",
                }
            )

        for m in _NOUN_CLUSTER_RE.finditer(line):
            violations.append(
                {
                    "line": lineno,
                    "rule": "noun_cluster",
                    "matched": m.group(0),
                    "suggestion": "Split noun cluster of >3 words using prepositions.",
                }
            )

        if eff_mode == "procedural":
            bm = _BULLET_PREFIX_RE.match(line)
            if bm and _MULTI_ACTION_RE.search(bm.group(1)):
                violations.append(
                    {
                        "line": lineno,
                        "rule": "multi_instruction_bullet",
                        "matched": bm.group(1)[:80],
                        "suggestion": "Keep one instruction per procedural step.",
                    }
                )

    sentences = [s.strip() for s in re.split(r"[.!?]+(?:\s+|\n|$)", prose_text) if s.strip()]
    max_sentence_words = 0
    for s in sentences:
        wc = len(re.findall(r"[A-Za-z0-9'-]+", s))
        if wc > max_sentence_words:
            max_sentence_words = wc
        if wc > word_limit:
            violations.append(
                {
                    "line": 1,
                    "rule": "sentence_too_long",
                    "matched": f"{wc} words",
                    "suggestion": f"Shorten sentence to <= {word_limit} words ({eff_mode} mode).",
                }
            )

    penalty = min(100.0, len(violations) * 10.0)
    score = round(max(0.0, 100.0 - penalty), 1)
    out: dict[str, Any] = {
        "passed": len(violations) == 0,
        "applicable": True,
        "skipped": False,
        "score": score,
        "mode": eff_mode,
        "language": eff_lang,
        "max_sentence_words": max_sentence_words,
        "violations": violations,
        "approved_replacements": replacements,
    }
    if policy is not None:
        out["policy"] = policy
    return out
