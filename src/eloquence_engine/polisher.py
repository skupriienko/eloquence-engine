"""Deterministic zero-dependency AI-slop & filler prose polisher (`eloquence-engine v2.1.0`)."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from .locales import detect_language, get_locale_pack


@dataclass(frozen=True, slots=True)
class PolishedResult:
    """Result of deterministic prose polishing."""

    text: str
    language: str
    removed_spans: tuple[str, ...]
    changed: bool

    def to_dict(self) -> dict[str, object]:
        return {
            "text": self.text,
            "language": self.language,
            "removed_spans": list(self.removed_spans),
            "changed": self.changed,
        }


_COMMON_OPENERS: tuple[str, ...] = (
    r"^\s*(?:certainly|sure|absolutely|great question)\s*!\s*",
    r"^\s*let(?:'s| us)\s+dive\s+in[.!]?\s*",
    r"^\s*in\s+today(?:'s|s)\s+fast-paced\s+world[,:]?\s*",
)

_COMMON_CLOSERS: tuple[str, ...] = (
    r"\s*i\s+hope\s+this\s+helps[!.]?\s*$",
    r"\s*feel\s+free\s+to\s+ask[^.!?]*[.!]?\s*$",
    r"\s*happy\s+to\s+help[!.]?\s*$",
)

_SAFE_JARGON_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bin order to\b", re.IGNORECASE), "to"),
    (re.compile(r"\bprior to\b", re.IGNORECASE), "before"),
    (re.compile(r"\butilize\b", re.IGNORECASE), "use"),
    (re.compile(r"\bat this point in time\b", re.IGNORECASE), "now"),
    (re.compile(r"\bприймати участь\b", re.IGNORECASE), "брати участь"),
    (re.compile(r"\bприймає участь\b", re.IGNORECASE), "бере участь"),
    (re.compile(r"\bприймають участь\b", re.IGNORECASE), "беруть участь"),
    (re.compile(r"\bна протязі\b", re.IGNORECASE), "протягом"),
    (re.compile(r"\bявляється\b", re.IGNORECASE), "є"),
    (re.compile(r"\bявляються\b", re.IGNORECASE), "є"),
    (re.compile(r"\bпо крайній мірі\b", re.IGNORECASE), "принаймні"),
    (re.compile(r"\bна сьогоднішній день\b", re.IGNORECASE), "нині"),
    (re.compile(r"\bв зв['’]язку з тим\b", re.IGNORECASE), "оскільки"),
    (re.compile(r"\bбільш детальніше\b", re.IGNORECASE), "докладніше"),
    (re.compile(r"\bсамий кращий\b", re.IGNORECASE), "найкращий"),
)


def _is_protected(span: str, protect_set: frozenset[str]) -> bool:
    low = span.strip().lower()
    return any(p in low for p in protect_set)


def _apply_jargon_replacements(segment: str, removed: list[str], protect_set: frozenset[str] = frozenset()) -> str:
    updated = segment
    for pat, repl in _SAFE_JARGON_REPLACEMENTS:

        def _sub(match: re.Match[str], target: str = repl) -> str:
            matched = match.group(0)
            if protect_set and _is_protected(matched, protect_set):
                return matched
            removed.append(f"{matched} -> {target}")
            if matched and matched[0].isupper() and target:
                return target[0].upper() + target[1:]
            return target

        updated = pat.sub(_sub, updated)
    return updated


def polish_prose(
    text: str,
    *,
    language: str = "auto",
    replace_jargon: bool = False,
    protect_terms: Sequence[str] = (),
) -> PolishedResult:
    """Strip RLHF throat-clearing openers/closers and optional safe jargon while preserving frontmatter and code fences."""
    raw = text or ""
    if not raw.strip():
        return PolishedResult(text=raw, language="en", removed_spans=(), changed=False)

    protect_set = frozenset((t or "").strip().lower() for t in protect_terms if (t or "").strip())
    lang = detect_language(raw, hint=language)
    pack = get_locale_pack(lang)

    frontmatter = ""
    body = raw
    if body.startswith("---\n"):
        idx = body.find("\n---\n", 4)
        if idx != -1:
            frontmatter = body[: idx + 5]
            body = body[idx + 5 :]

    removed: list[str] = []
    # Preserve fenced code blocks untouched by splitting on triple backticks
    parts = body.split("```")

    for pat in (*_COMMON_OPENERS, *pack.opener_patterns):
        m = re.match(pat, parts[0], flags=re.IGNORECASE)
        if m and not (protect_set and _is_protected(m.group(0), protect_set)):
            removed.append(m.group(0).strip())
            parts[0] = parts[0][m.end() :]

    if len(parts) == 1:
        for pat in (*_COMMON_CLOSERS, *pack.closer_patterns):
            m = re.search(pat, parts[0], flags=re.IGNORECASE)
            if m and not (protect_set and _is_protected(m.group(0), protect_set)):
                removed.append(m.group(0).strip())
                parts[0] = parts[0][: m.start()].rstrip()
    elif len(parts) % 2 == 1 and parts[-1].strip():
        tail_prose = parts[-1]
        for pat in (*_COMMON_CLOSERS, *pack.closer_patterns):
            m = re.search(pat, tail_prose, flags=re.IGNORECASE)
            if m and not (protect_set and _is_protected(m.group(0), protect_set)):
                removed.append(m.group(0).strip())
                tail_prose = tail_prose[: m.start()].rstrip()
        parts[-1] = tail_prose

    if replace_jargon:
        for idx in range(0, len(parts), 2):
            parts[idx] = _apply_jargon_replacements(parts[idx], removed, protect_set)

    rebuilt = parts[0].lstrip()
    if len(parts) > 1:
        rebuilt += "```" + "```".join(parts[1:])

    cleaned = (frontmatter + rebuilt).strip()
    return PolishedResult(
        text=cleaned,
        language=lang,
        removed_spans=tuple(removed),
        changed=cleaned != raw.strip(),
    )
