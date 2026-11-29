"""Deterministic zero-dependency AI-slop & filler prose polisher (`eloquence-engine v2.0.0`)."""

from __future__ import annotations

import re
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


def polish_prose(text: str, *, language: str = "auto") -> PolishedResult:
    """Strip RLHF throat-clearing openers/closers while preserving frontmatter and code fences."""
    raw = text or ""
    if not raw.strip():
        return PolishedResult(text=raw, language="en", removed_spans=(), changed=False)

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
    if len(parts) == 1:
        prose_head = parts[0]
        prose_tail = ""
    else:
        prose_head = parts[0]
        prose_tail = "```" + "```".join(parts[1:])

    for pat in (*_COMMON_OPENERS, *pack.opener_patterns):
        m = re.match(pat, prose_head, flags=re.IGNORECASE)
        if m:
            removed.append(m.group(0).strip())
            prose_head = prose_head[m.end() :]

    if len(parts) == 1:
        for pat in (*_COMMON_CLOSERS, *pack.closer_patterns):
            m = re.search(pat, prose_head, flags=re.IGNORECASE)
            if m:
                removed.append(m.group(0).strip())
                prose_head = prose_head[: m.start()].rstrip()
    else:
        if len(parts) % 2 == 1 and parts[-1].strip():
            tail_prose = parts[-1]
            for pat in (*_COMMON_CLOSERS, *pack.closer_patterns):
                m = re.search(pat, tail_prose, flags=re.IGNORECASE)
                if m:
                    removed.append(m.group(0).strip())
                    tail_prose = tail_prose[: m.start()].rstrip()
            parts[-1] = tail_prose
            prose_tail = "```" + "```".join(parts[1:])

    cleaned = (frontmatter + prose_head.lstrip() + prose_tail).strip()
    return PolishedResult(
        text=cleaned,
        language=lang,
        removed_spans=tuple(removed),
        changed=cleaned != raw.strip(),
    )
