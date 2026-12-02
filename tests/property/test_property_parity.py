"""Property-based parity tests between eloquence-rs worker and Python fallback."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from eloquence_engine.rust_core import analyze_prose_fast


@given(
    text=st.text(
        alphabet=st.characters(categories=("L", "N", "Zs"), min_codepoint=32, max_codepoint=126)
        | st.sampled_from(["\n", ".", ",", "!", "?", "—", "-"]),
        max_size=200,
    )
)
@settings(max_examples=35, deadline=None)
def test_rust_python_parity_property(text: str) -> None:
    rs = analyze_prose_fast(text, force_python=False)
    py = analyze_prose_fast(text, force_python=True)
    for key in (
        "script_family",
        "chars",
        "bytes",
        "words",
        "cjk_chars",
        "sentences",
        "paragraphs",
        "headings",
        "bullets",
        "tables",
        "code_blocks",
        "em_dashes",
        "ai_slop_hits",
        "bureaucratic_jargon_hits",
        "euphony_clashes",
    ):
        assert rs[key] == py[key], f"Mismatch on {key}: rust={rs[key]} py={py[key]}"
