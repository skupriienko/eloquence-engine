"""Classic TDD tests for global, clean-room, multilingual `eloquence-engine v2.0.0` (Python + Rust cdylib)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parents[1]


def test_zero_internal_or_proprietary_leaks() -> None:
    """Guarantee 0 internal framework names, 0 private paths, 0 modern proprietary IP, and 0 locale-locked keys."""
    forbidden = (
        "tok" + "qor",
        "v" + "ue",
        "ву" + "е",
        "/home" + "/",
        "/mnt" + "/",
        "domains/" + "eloquence",
        "slov" + "nyk",
        "izbor" + "nyk",
        "mem" + "palace",
        "ted " + "talk",
        "chris " + "anderson",
        "chris " + "voss",
        "nancy " + "duarte",
        "res" + "onate",
        "barbara " + "minto",
        "eugene " + "schwartz",
        "michael " + "alley",
        "o're" + "illy",
        "prag" + "prog",
        "uk_calque" + "_hits",
        "uk_euphony" + "_clashes",
    )
    scan_dirs = (
        PKG_ROOT / "src",
        PKG_ROOT / "rust" / "src",
        PKG_ROOT / "docs",
        PKG_ROOT / "examples",
    )
    scan_files = (
        PKG_ROOT / "README.md",
        PKG_ROOT / "SKILL.md",
        PKG_ROOT / "pyproject.toml",
        PKG_ROOT / "CHANGELOG.md",
        PKG_ROOT / "rust" / "Cargo.toml",
    )
    targets: list[Path] = [f for f in scan_files if f.is_file()]
    for d in scan_dirs:
        if d.is_dir():
            for p in d.rglob("*"):
                if p.is_file() and p.suffix in {".py", ".rs", ".md", ".toml", ".yml", ".yaml", ".txt"}:
                    targets.append(p)

    for path in targets:
        low = path.read_text(encoding="utf-8", errors="replace").lower()
        for needle in forbidden:
            assert needle not in low, f"Leak detected in {path}: {needle!r}"


def test_rust_backend_loaded_and_multilingual_cjk_parity() -> None:
    from eloquence_engine.rust_bridge import analyze_prose_fast, backend_info

    info = backend_info()
    assert info["available"] is True, info
    assert Path(info["library_path"]).is_file()

    sample = (
        "---\ntitle: Global Memo\n---\n\n"
        "# Concrete Decision\n\n"
        "| Option | Latency |\n| :--- | ---: |\n| Rust | 80 us |\n\n"
        "The worker dropped three webhooks during failover. "
        "We added an idempotency key in PostgreSQL. "
        "Latency fell from 420 ms to 19 ms.\n\n"
        "```python\nprint('delve tapestry')\n```\n\n"
        "This serves as a reminder. У академічному звіті і у офісі прийнято приймати участь."
    )
    rs = analyze_prose_fast(sample, force_python=False)
    py = analyze_prose_fast(sample, force_python=True)

    assert rs["backend"] == "rust"
    assert py["backend"] == "python"
    for key in (
        "words",
        "cjk_chars",
        "sentences",
        "paragraphs",
        "headings",
        "tables",
        "code_blocks",
        "ai_slop_hits",
        "bureaucratic_jargon_hits",
        "euphony_clashes",
    ):
        assert rs[key] == py[key], f"Mismatch on {key}: rust={rs[key]} vs py={py[key]}"
    assert rs["tables"] == 1
    assert rs["bureaucratic_jargon_hits"] >= 2
    assert rs["euphony_clashes"] >= 1

    cjk_sample = "データベースの障害が復旧しました。遅延は420ミリ秒から19ミリ秒に低下しました。"
    rs_cjk = analyze_prose_fast(cjk_sample, force_python=False)
    py_cjk = analyze_prose_fast(cjk_sample, force_python=True)
    assert rs_cjk["script_family"] == "cjk"
    assert rs_cjk["cjk_chars"] == py_cjk["cjk_chars"]
    assert rs_cjk["words"] == py_cjk["words"]
    assert rs_cjk["words"] >= 20


def test_locales_polisher_svg_and_16_surfaces() -> None:
    from eloquence_engine import (
        audit_human_presentation,
        compose_human_blueprint,
        get_taxonomy_catalog,
        list_supported_locales,
        polish_prose,
        register_locale_pack,
        render_scorecard_svg,
    )

    locales = list_supported_locales()
    for code in ("en", "es", "fr", "de", "pt", "it", "uk", "ja", "zh", "ar"):
        assert code in locales, f"Missing locale {code}"

    register_locale_pack("pl", name="Polish", ai_slop_phrases=("warto zauważyć, że",))
    assert "pl" in list_supported_locales()

    cat = get_taxonomy_catalog()
    assert len(cat["usage_domains"]) == 8
    assert len(cat["audience_archetypes"]) == 8
    assert len(cat["intent_goals"]) == 8
    assert len(cat["target_surfaces"]) == 16
    assert "legal_forensic_brief" in cat["target_surfaces"]
    assert len(cat["interpersonal_modes"]) == 4
    assert len(cat["task_modes"]) == 4
    assert len(cat["rhetorical_canons"]) == 8
    assert len(cat["methodologies"]) >= 12

    bp = compose_human_blueprint(
        audience="executive_board",
        intent="persuade_decide",
        usage_domain="executive_business",
        target_surface="executive_brief",
        task_mode="write",
        language="de",
        key_results=["Latenz sank von 420 ms auf 19 ms"],
        conclusions=["Deployment am Donnerstag um 10:00 UTC freigeben"],
    )
    assert bp["passed"] is True
    assert bp["context"]["language"] == "de"

    dirty = (
        "Certainly! Let's dive in. In today's fast-paced world, this serves as a game-changer.\n\n"
        "Latency dropped from 420 ms to 19 ms after adding PostgreSQL idempotency.\n\n"
        "I hope this helps!"
    )
    polished = polish_prose(dirty, language="en")
    assert polished.changed is True
    assert "Certainly!" not in polished.text
    assert "I hope this helps!" not in polished.text
    assert "420 ms to 19 ms" in polished.text

    audit_bad = audit_human_presentation(dirty, target_surface="email", audience="executive_board")
    assert audit_bad["passed"] is False
    assert len(audit_bad["diagnostics"]) >= 1
    assert "line" in audit_bad["diagnostics"][0]
    assert "cognitive_load_index" in audit_bad

    svg = render_scorecard_svg(audit_bad)
    assert svg.startswith("<svg") and svg.strip().endswith("</svg>")


def test_cli_catalog_polish_and_locales() -> None:
    for args in (
        ["catalog", "--json"],
        ["locales", "--json"],
        ["polish", "--text", "Certainly! Latency is 19 ms. I hope this helps!", "--json"],
    ):
        res = subprocess.run(
            [sys.executable, "-m", "eloquence_engine.cli", *args],
            capture_output=True,
            text=True,
            timeout=15,
            shell=False,
            check=False,
        )
        assert res.returncode == 0, res.stderr
        data = json.loads(res.stdout)
        assert isinstance(data, dict)
