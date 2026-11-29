"""Zero-dependency SVG scorecard renderer for `eloquence-engine v2.1.0`."""

from __future__ import annotations

from html import escape
from typing import Any


def render_scorecard_svg(report: dict[str, Any]) -> str:
    """Render a crisp, light-atelier SVG scorecard from an `audit_human_presentation` report."""
    score = float(report.get("score", 0.0))
    passed = bool(report.get("passed", False))
    surface = escape(str(report.get("target_surface", "general")))
    lang = escape(str(report.get("language", "en")).upper())
    metrics = report.get("metrics") or {}
    backend = escape(str(metrics.get("backend", "python")))
    sigma = float(metrics.get("sentence_words_stddev", 0.0))
    words = int(metrics.get("words", 0))
    slop = int(metrics.get("ai_slop_hits", 0))
    jargon = int(metrics.get("bureaucratic_jargon_hits", 0))
    badge_color = "#15803d" if passed else "#b45309"
    badge_text = "PASS" if passed else "NEEDS POLISH"
    bar_w = int(max(0.0, min(100.0, score)) * 3.2)

    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="520" height="170" viewBox="0 0 520 170" role="img" '
        'aria-label="Eloquence Audit Scorecard">\n'
        '  <rect width="520" height="170" rx="10" fill="#faf9f6" stroke="#d6d3cd" stroke-width="1.5"/>\n'
        '  <text x="20" y="32" font-family="ui-sans-serif,system-ui,sans-serif" font-size="15" font-weight="700" fill="#1c1917">'
        f'Eloquence Audit · {surface} ({lang})</text>\n'
        f'  <rect x="380" y="14" width="120" height="24" rx="12" fill="{badge_color}"/>\n'
        '  <text x="440" y="30" text-anchor="middle" font-family="ui-monospace,monospace" font-size="11" font-weight="700" fill="#ffffff">'
        f'{badge_text}</text>\n'
        '  <text x="20" y="68" font-family="ui-monospace,monospace" font-size="24" font-weight="700" fill="#1c1917">'
        f'{score:.1f}/100</text>\n'
        '  <rect x="160" y="50" width="320" height="14" rx="7" fill="#e7e5e4"/>\n'
        f'  <rect x="160" y="50" width="{bar_w}" height="14" rx="7" fill="{badge_color}"/>\n'
        '  <text x="20" y="106" font-family="ui-monospace,monospace" font-size="12" fill="#44403c">'
        f'Words: {words}  |  Cadence sigma: {sigma:.2f}  |  AI-slop: {slop}  |  Jargon: {jargon}</text>\n'
        '  <text x="20" y="138" font-family="ui-monospace,monospace" font-size="11" fill="#78716c">'
        f'Engine backend: {backend} (C-ABI / zero-dep)  |  eloquence-engine v2.1.0</text>\n'
        "</svg>\n"
    )
