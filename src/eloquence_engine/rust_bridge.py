"""Rust C-ABI bridge (`libeloquence_rs.so`) v2.0.0 with 1:1 pure-Python fallback."""

from __future__ import annotations

import ctypes
import json
import math
import time
from pathlib import Path
from typing import Any

_AI_SLOP_MARKERS: tuple[str, ...] = (
    "certainly!",
    "great question!",
    "let's dive in",
    "let us dive in",
    "in today's fast-paced world",
    "delve",
    "tapestry",
    "testament to",
    "game-changer",
    "game changer",
    "i hope this helps",
    "feel free to ask",
    "it's not just",
    "it is not just",
    "en resumen, cabe destacar",
    "en el mundo actual tan acelerado",
    "il convient de noter que",
    "dans le monde actuel en pleine évolution",
    "es ist wichtig zu beachten, dass",
    "in der heutigen schnelllebigen welt",
    "vale ressaltar que",
    "у сучасному швидкоплинному світі",
    "варто зазначити, що",
    "відіграє ключову роль",
    "сподіваюся, це допоможе",
    "це не просто",
)

_BUREAUCRATIC_JARGON_MARKERS: tuple[str, ...] = (
    "serves as",
    "stands as",
    "functions as",
    "utilize",
    "leverage",
    "synergy",
    "paradigm shift",
    "in order to",
    "at the end of the day",
    "sirve como",
    "actúa como",
    "sert de",
    "dient als",
    "приймати участь",
    "приймає участь",
    "приймають участь",
    "на протязі",
    "являється",
    "являються",
    "по крайній мірі",
    "в зв'язку з тим",
    "в зв’язку з тим",
    "діючий",
    "існуючий",
    "працюючий",
    "виконуючий",
    "більш детальніше",
    "самий кращий",
)

_ABSTRACT_SUFFIXES: tuple[str, ...] = (
    "ість",
    "ння",
    "tion",
    "ment",
    "ness",
    "ity",
    "ción",
    "sión",
    "ung",
    "keit",
    "heit",
)
_VOWELS = frozenset("аеєиіїоуюяАЕЄИІЇОУЮЯaeiouyAEIOUY")


def _find_library_path() -> Path | None:
    root = Path(__file__).resolve().parents[2]
    candidates = (
        root / "rust" / "target" / "release" / "libeloquence_rs.so",
        root / "rust" / "target" / "debug" / "libeloquence_rs.so",
        root / "rust" / "target" / "release" / "libeloquence_rs.dylib",
    )
    for c in candidates:
        if c.is_file():
            return c
    return None


_LIB_PATH = _find_library_path()
_LIB: ctypes.CDLL | None = None
if _LIB_PATH is not None:
    try:
        _LIB = ctypes.CDLL(str(_LIB_PATH))
        _LIB.eloquence_analyze_utf8.argtypes = [
            ctypes.c_char_p,
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        _LIB.eloquence_analyze_utf8.restype = ctypes.c_void_p
        _LIB.eloquence_free_buf.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
        _LIB.eloquence_free_buf.restype = None
    except OSError:
        _LIB = None


def backend_info() -> dict[str, Any]:
    """Return active C-ABI backend metadata."""
    return {
        "available": _LIB is not None,
        "backend": "rust" if _LIB is not None else "python",
        "library_path": str(_LIB_PATH) if _LIB is not None and _LIB_PATH is not None else "",
    }


def _is_cjk_char(ch: str) -> bool:
    u = ord(ch)
    return (0x4E00 <= u <= 0x9FFF) or (0x3400 <= u <= 0x4DBF) or (0x3040 <= u <= 0x30FF)


def _is_arabic_char(ch: str) -> bool:
    u = ord(ch)
    return (0x0600 <= u <= 0x06FF) or (0x0750 <= u <= 0x077F)


def _is_cyrillic_char(ch: str) -> bool:
    return 0x0400 <= ord(ch) <= 0x04FF


def _is_table_separator(trimmed: str) -> bool:
    return (
        trimmed.startswith("|")
        and "---" in trimmed
        and all(c in "|-: \t" for c in trimmed)
    )


def _strip_frontmatter_and_code(input_text: str) -> tuple[str, int, int, int, int, int]:
    text = input_text
    if text.startswith("---\n"):
        rest = text[4:]
        end_idx = rest.find("\n---\n")
        if end_idx != -1:
            text = rest[end_idx + 5 :]
        else:
            end_idx2 = rest.find("\n---")
            if end_idx2 != -1:
                text = rest[end_idx2 + 4 :]

    out_lines: list[str] = []
    in_code = False
    code_blocks = 0
    headings = 0
    bullets = 0
    tables = 0
    heading_jumps = 0
    prev_heading_level = 0

    for raw_line in text.splitlines():
        trimmed = raw_line.lstrip()
        if trimmed.startswith("```"):
            if not in_code:
                code_blocks += 1
            in_code = not in_code
            out_lines.append("")
            continue
        if in_code:
            continue

        if _is_table_separator(trimmed.rstrip()):
            tables += 1
            continue

        if trimmed.startswith("#"):
            level = 0
            while level < len(trimmed) and trimmed[level] == "#":
                level += 1
            if 1 <= level <= 6 and level < len(trimmed) and trimmed[level] == " ":
                headings += 1
                if prev_heading_level > 0 and level > prev_heading_level + 1:
                    heading_jumps += 1
                prev_heading_level = level
                out_lines.append(trimmed[level:].strip())
                continue

        if trimmed.startswith("- ") or trimmed.startswith("* "):
            bullets += 1
            out_lines.append(trimmed[2:])
            continue

        out_lines.append(raw_line)

    prose = "\n".join(out_lines) + ("\n" if out_lines else "")
    return prose, code_blocks, headings, bullets, tables, heading_jumps


def _is_boundary(ch: str | None) -> bool:
    return ch is None or (not ch.isalnum() and ch != "_")


def _count_substring_hits(lowered: str, markers: tuple[str, ...]) -> int:
    total = 0
    for marker in markers:
        start = 0
        while True:
            pos = lowered.find(marker, start)
            if pos == -1:
                break
            end = pos + len(marker)
            prev_c = lowered[pos - 1] if pos > 0 else None
            next_c = lowered[end] if end < len(lowered) else None
            if _is_boundary(prev_c) and _is_boundary(next_c):
                total += 1
            start = end
    return total


def _py_analyze_utf8(text: str) -> dict[str, Any]:
    prose, code_blocks, headings, bullets, tables, heading_jumps = _strip_frontmatter_and_code(text)
    chars = len(prose)
    bytes_len = len(prose.encode("utf-8"))
    em_dashes = prose.count("—")

    paragraphs = 0
    long_paragraphs = 0
    for block in prose.split("\n\n"):
        trimmed = block.strip()
        if not trimmed:
            continue
        paragraphs += 1
        block_cjk = sum(1 for c in trimmed if _is_cjk_char(c))
        if len(trimmed.split()) + block_cjk > 95:
            long_paragraphs += 1

    sentence_lengths: list[int] = []
    cur_sentence_words = 0
    words_vec: list[str] = []
    cur_word: list[str] = []
    abstract_noun_hits = 0
    concrete_markers = 0
    cjk_chars = 0
    latin_chars = 0
    cyrillic_chars = 0
    arabic_chars = 0

    def _flush_word() -> None:
        nonlocal cur_sentence_words, abstract_noun_hits, concrete_markers
        if not cur_word:
            return
        w_clean = "".join(cur_word).strip("'’-")
        cur_word.clear()
        if not w_clean:
            return
        cur_sentence_words += 1
        w_low = w_clean.lower()
        if any("0" <= c <= "9" for c in w_clean):
            concrete_markers += 1
        if any(len(w_low) > len(suf) + 2 and w_low.endswith(suf) for suf in _ABSTRACT_SUFFIXES):
            abstract_noun_hits += 1
        words_vec.append(w_low)

    for ch in prose:
        if _is_cjk_char(ch):
            _flush_word()
            cjk_chars += 1
            cur_sentence_words += 1
            words_vec.append(ch)
            continue
        if _is_cyrillic_char(ch):
            cyrillic_chars += 1
        elif _is_arabic_char(ch):
            arabic_chars += 1
        elif ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            latin_chars += 1

        if ch.isalnum() or ch in ("_", "'", "’", "-"):
            cur_word.append(ch)
        else:
            _flush_word()
            if ch in (".", "!", "?", "。", "！", "？", "؟") and cur_sentence_words > 0:
                sentence_lengths.append(cur_sentence_words)
                cur_sentence_words = 0
    _flush_word()
    if cur_sentence_words > 0:
        sentence_lengths.append(cur_sentence_words)

    if cjk_chars > latin_chars and cjk_chars > cyrillic_chars:
        script_family = "cjk"
    elif arabic_chars > latin_chars and arabic_chars > cyrillic_chars:
        script_family = "arabic"
    elif cyrillic_chars > 0 and latin_chars > 0 and min(cyrillic_chars, latin_chars) * 4 > max(cyrillic_chars, latin_chars):
        script_family = "mixed"
    elif cyrillic_chars > latin_chars:
        script_family = "cyrillic"
    elif latin_chars > 0:
        script_family = "latin"
    else:
        script_family = "empty"

    words = len(words_vec)
    sentences = len(sentence_lengths)
    first_sentence_words = sentence_lengths[0] if sentence_lengths else 0
    sentence_words_min = min(sentence_lengths) if sentence_lengths else 0
    sentence_words_max = max(sentence_lengths) if sentence_lengths else 0
    sentence_words_mean = (sum(sentence_lengths) / sentences) if sentences > 0 else 0.0
    if sentences >= 2:
        var = sum((x - sentence_words_mean) ** 2 for x in sentence_lengths) / sentences
        sentence_words_stddev = math.sqrt(var)
    else:
        sentence_words_stddev = 0.0

    monotone_streak_max = 1 if sentences > 0 else 0
    cur_streak = 1 if sentences > 0 else 0
    for i in range(len(sentence_lengths) - 1):
        if abs(sentence_lengths[i] - sentence_lengths[i + 1]) <= 3:
            cur_streak += 1
            if cur_streak > monotone_streak_max:
                monotone_streak_max = cur_streak
        else:
            cur_streak = 1

    euphony_clashes = 0
    for i in range(len(words_vec) - 1):
        if len(words_vec[i]) > 1 and words_vec[i] == words_vec[i + 1]:
            euphony_clashes += 1
    for i in range(len(words_vec) - 2):
        prev_w, mid_w, next_w = words_vec[i], words_vec[i + 1], words_vec[i + 2]
        pl, nf = prev_w[-1], next_w[0]
        if mid_w in ("у", "і") and pl in _VOWELS and nf in _VOWELS or mid_w == "в" and pl.isalpha() and pl not in _VOWELS and nf.isalpha() and nf not in _VOWELS:
            euphony_clashes += 1

    lowered = prose.lower()
    return {
        "backend": "python",
        "script_family": script_family,
        "chars": chars,
        "bytes": bytes_len,
        "words": words,
        "cjk_chars": cjk_chars,
        "sentences": sentences,
        "paragraphs": paragraphs,
        "headings": headings,
        "bullets": bullets,
        "tables": tables,
        "code_blocks": code_blocks,
        "em_dashes": em_dashes,
        "sentence_words_mean": round(sentence_words_mean, 3),
        "sentence_words_stddev": round(sentence_words_stddev, 3),
        "sentence_words_min": sentence_words_min,
        "sentence_words_max": sentence_words_max,
        "monotone_streak_max": monotone_streak_max,
        "first_sentence_words": first_sentence_words,
        "long_paragraphs": long_paragraphs,
        "heading_jumps": heading_jumps,
        "ai_slop_hits": _count_substring_hits(lowered, _AI_SLOP_MARKERS),
        "bureaucratic_jargon_hits": _count_substring_hits(lowered, _BUREAUCRATIC_JARGON_MARKERS),
        "euphony_clashes": euphony_clashes,
        "abstract_noun_hits": abstract_noun_hits,
        "concrete_markers": concrete_markers,
    }


def analyze_prose_fast(text: str, *, force_python: bool = False) -> dict[str, Any]:
    """Analyze human-facing prose via Rust C-ABI when available, else pure-Python."""
    if not force_python and _LIB is not None:
        raw = (text or "").encode("utf-8")
        out_len = ctypes.c_size_t(0)
        ptr = _LIB.eloquence_analyze_utf8(raw, len(raw), ctypes.byref(out_len))
        if ptr:
            try:
                payload = ctypes.string_at(ptr, out_len.value).decode("utf-8")
                return dict(json.loads(payload))
            finally:
                _LIB.eloquence_free_buf(ptr, out_len.value)
    return _py_analyze_utf8(text or "")


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    """Compare Rust C-ABI vs pure-Python latency on a representative multilingual passage."""
    sample = (
        "# Architectural Memo\n\n"
        "The payment worker dropped three webhooks during failover. "
        "We moved dispatch into the same PostgreSQL transaction. "
        "Latency fell from 420 ms to 19 ms.\n\n"
        "データベースの障害が復旧しました。遅延は低下しました。"
    ) * 6
    iters = max(1, int(iterations))

    t0 = time.perf_counter_ns()
    for _ in range(iters):
        analyze_prose_fast(sample, force_python=False)
    rs_us = (time.perf_counter_ns() - t0) / (1000.0 * iters)

    t1 = time.perf_counter_ns()
    for _ in range(iters):
        analyze_prose_fast(sample, force_python=True)
    py_us = (time.perf_counter_ns() - t1) / (1000.0 * iters)

    return {
        "iterations": iters,
        "rust_available": _LIB is not None,
        "rust_us": round(rs_us, 2),
        "python_us": round(py_us, 2),
        "speedup": round(py_us / max(rs_us, 0.01), 2),
    }
