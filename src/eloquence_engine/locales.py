"""Extensible multilingual locale packs for `eloquence-engine v2.0.0`."""

from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class LocalePack:
    """Language-specific style, anti-slop, and euphonics pack."""

    code: str
    name: str
    script: str
    ai_slop_phrases: tuple[str, ...] = ()
    jargon_phrases: tuple[str, ...] = ()
    opener_patterns: tuple[str, ...] = ()
    closer_patterns: tuple[str, ...] = ()
    guidance: str = ""


_BUILTIN_LOCALES: dict[str, LocalePack] = {
    "en": LocalePack(
        code="en",
        name="English",
        script="latin",
        ai_slop_phrases=(
            "certainly!",
            "let's dive in",
            "delve",
            "tapestry",
            "testament to",
            "game-changer",
            "i hope this helps",
            "here's the thing:",
            "let that sink in",
            "full stop.",
            "the future isn't coming",
        ),
        jargon_phrases=("serves as", "utilize", "leverage", "synergy", "paradigm shift", "in order to"),
        opener_patterns=(
            r"^\s*(?:certainly|sure|absolutely|great question)\s*!\s*",
            r"^\s*let(?:'s| us)\s+dive\s+in[.!]?\s*",
        ),
        closer_patterns=(r"\s*i\s+hope\s+this\s+helps[!.]?\s*$", r"\s*feel\s+free\s+to\s+ask[^.!?]*[.!]?\s*$"),
        guidance="Use active voice, concrete subjects, and direct opening hooks.",
    ),
    "es": LocalePack(
        code="es",
        name="Spanish",
        script="latin",
        ai_slop_phrases=("en resumen, cabe destacar", "en el mundo actual tan acelerado"),
        jargon_phrases=("sirve como", "actúa como"),
        opener_patterns=(r"^\s*¡?(?:claro|por supuesto)[!.]\s*",),
        closer_patterns=(r"\s*¡?espero que esto ayude[!.]?\s*$",),
        guidance="Prefer active verbs and concise clauses without pompous copulas.",
    ),
    "fr": LocalePack(
        code="fr",
        name="French",
        script="latin",
        ai_slop_phrases=(
            "il convient de noter que",
            "dans le monde actuel en pleine évolution",
            "il convient de noter",
            "plonger dans",
            "tapisserie",
        ),
        jargon_phrases=("sert de",),
        opener_patterns=(r"^\s*(?:bien sûr|certainement)[!.]\s*",),
        closer_patterns=(r"\s*j'espère que cela vous aidera[!.]?\s*$",),
        guidance="Keep nominalizations low and preserve crisp logical transitions.",
    ),
    "de": LocalePack(
        code="de",
        name="German",
        script="latin",
        ai_slop_phrases=(
            "es ist wichtig zu beachten, dass",
            "in der heutigen schnelllebigen welt",
            "es ist wichtig zu beachten",
            "zusammenfassend lässt sich sagen",
            "spielt eine entscheidende rolle",
        ),
        jargon_phrases=("dient als",),
        opener_patterns=(r"^\s*(?:natürlich|gerne)[!.]\s*",),
        closer_patterns=(r"\s*ich hoffe, das hilft[!.]?\s*$",),
        guidance="Front-load the main verb and avoid nested bureaucratic noun chains.",
    ),
    "pt": LocalePack(
        code="pt",
        name="Portuguese",
        script="latin",
        ai_slop_phrases=("vale ressaltar que",),
        guidance="Favor direct verbs and concrete examples before abstraction.",
    ),
    "it": LocalePack(
        code="it",
        name="Italian",
        script="latin",
        ai_slop_phrases=("vale la pena notare che",),
        guidance="Maintain natural spoken cadence and clear subject-verb proximity.",
    ),
    "uk": LocalePack(
        code="uk",
        name="Ukrainian",
        script="cyrillic",
        ai_slop_phrases=(
            "у сучасному швидкоплинному світі",
            "варто зазначити, що",
            "відіграє ключову роль",
            "сподіваюся, це допоможе",
            "це не просто",
        ),
        jargon_phrases=("приймати участь", "на протязі", "являється", "діючий", "існуючий", "працюючий", "виконуючий"),
        opener_patterns=(r"^\s*(?:звісно|звичайно|чудове запитання)[!.]\s*",),
        closer_patterns=(r"\s*сподіваюся,\s*це\s+допоможе[!.]?\s*$",),
        guidance="Maintain у/в and і/й euphony, active verbs, and zero bureaucratic calques.",
    ),
    "ja": LocalePack(
        code="ja",
        name="Japanese",
        script="cjk",
        ai_slop_phrases=("と言えるでしょう", "重要な役割を果たし", "いかがでしょうか"),
        guidance="Balance Desu/Masu vs Da/De-aru register to audience and state conclusions clearly.",
    ),
    "zh": LocalePack(
        code="zh",
        name="Chinese",
        script="cjk",
        ai_slop_phrases=("总而言之", "值得注意的是", "赋能", "抓手"),
        guidance="Use concise topic-comment flow and separate evidence from takeaway.",
    ),
    "ar": LocalePack(
        code="ar",
        name="Arabic",
        script="arabic",
        guidance="Preserve clear root-verb precision and rhythmic sentence variation.",
    ),
}

_LOCALE_REGISTRY: dict[str, LocalePack] = dict(_BUILTIN_LOCALES)


def register_locale_pack(
    code: str,
    *,
    name: str,
    script: str = "latin",
    ai_slop_phrases: tuple[str, ...] = (),
    jargon_phrases: tuple[str, ...] = (),
    opener_patterns: tuple[str, ...] = (),
    closer_patterns: tuple[str, ...] = (),
    guidance: str = "",
) -> LocalePack:
    """Register or override a custom language pack at runtime."""
    norm = (code or "").strip().lower()
    if not norm:
        raise ValueError("Locale code must not be empty.")
    pack = LocalePack(
        code=norm,
        name=name or norm.upper(),
        script=script,
        ai_slop_phrases=tuple(ai_slop_phrases),
        jargon_phrases=tuple(jargon_phrases),
        opener_patterns=tuple(opener_patterns),
        closer_patterns=tuple(closer_patterns),
        guidance=guidance or f"Maintain clarity, varied cadence, and zero filler in {name or norm}.",
    )
    _LOCALE_REGISTRY[norm] = pack
    return pack


def get_locale_pack(code: str) -> LocalePack:
    """Retrieve a registered locale pack, falling back cleanly to a generic pack for unknown ISO codes."""
    norm = (code or "en").strip().lower()
    if norm in _LOCALE_REGISTRY:
        return _LOCALE_REGISTRY[norm]
    return LocalePack(
        code=norm,
        name=norm.upper(),
        script="unicode",
        guidance="Maintain clarity, concrete subjects, varied cadence, and zero filler.",
    )


def list_supported_locales() -> dict[str, dict[str, str]]:
    """Return metadata for all built-in and custom-registered locales."""
    return {
        code: {"name": pack.name, "script": pack.script, "guidance": pack.guidance}
        for code, pack in sorted(_LOCALE_REGISTRY.items())
    }


def detect_language(text: str, hint: str = "auto") -> str:
    """Detect primary language code from text or honor explicit ISO hint."""
    if hint and hint != "auto":
        return hint.strip().lower()
    if re.search(r"[\u3040-\u30FF]", text):
        return "ja"
    if re.search(r"[\u4E00-\u9FFF]", text):
        return "zh"
    if re.search(r"[\u0600-\u06FF]", text):
        return "ar"
    if re.search(r"[іїєґІЇЄҐ]", text) or re.search(r"[\u0400-\u04FF]", text):
        return "uk"
    return "en"
