"""Classic TDD tests for global, clean-room, multilingual `eloquence-engine v2.3.0` (Python + Pure-Safe-Rust)."""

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
                if ".egg-info" in str(p):
                    continue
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


def test_locales_polisher_svg_and_17_surfaces() -> None:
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
    assert len(cat["target_surfaces"]) == 17
    assert "legal_forensic_brief" in cat["target_surfaces"]
    assert "encyclopedic_article" in cat["target_surfaces"]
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


def test_locale_pack_runtime_audit_and_structural_metrics() -> None:
    from eloquence_engine import audit_human_presentation, register_locale_pack

    register_locale_pack(
        "nl",
        name="Dutch",
        ai_slop_phrases=("het is belangrijk om op te merken",),
        jargon_phrases=("fungeert als",),
    )
    nl_text = "Het is belangrijk om op te merken dat dit fungeert als een brug."
    nl_rep = audit_human_presentation(nl_text, target_surface="email", language="nl")
    assert nl_rep["locale_slop_hits"] >= 1
    assert nl_rep["metrics"]["ai_slop_hits"] >= 1
    assert nl_rep["metrics"]["bureaucratic_jargon_hits"] >= 1
    assert any(d["line"] == 1 and d["matched"] == "het is belangrijk om op te merken" for d in nl_rep["diagnostics"])
    assert any(d["line"] == 1 and d["matched"] == "fungeert als" for d in nl_rep["diagnostics"])

    slop_text = (
        "It's not about speed, it's about reliability. "
        "The worker was deployed and logs were analyzed, underscoring our commitment. "
        "One — two — three — four — five — six."
    )
    rep = audit_human_presentation(slop_text, target_surface="rfc_adr_memo", language="en")
    assert isinstance(rep["readability_ari"], float)
    assert rep["readability_ari"] >= 0.0
    assert rep["passive_voice_hits"] >= 2
    assert rep["structural_slop_hits"] >= 2


def test_polisher_replace_jargon_preserves_fences_and_frontmatter() -> None:
    from eloquence_engine import polish_prose

    sample = (
        "---\n"
        "note: in order to utilize\n"
        "---\n\n"
        "Certainly! We must utilize this prior to launch in order to ship at this point in time.\n\n"
        "```python\n"
        "# utilize in order to prior to\n"
        "```\n\n"
        "Потрібно приймати участь, бо це самий кращий варіант.\n"
    )
    unchanged = polish_prose(sample, language="en")
    assert "utilize" in unchanged.text

    polished = polish_prose(sample, language="en", replace_jargon=True)
    assert polished.changed is True
    assert "note: in order to utilize" in polished.text
    assert "# utilize in order to prior to" in polished.text
    assert "use this before launch to ship now" in polished.text
    assert "брати участь" in polished.text
    assert "найкращий" in polished.text


def test_ste100_verifier_rules_and_modes() -> None:
    from eloquence_engine import audit_ste100

    bad = (
        "---\ntitle: utilize\n---\n\n"
        "```bash\necho utilize\n```\n\n"
        "1. First open the valve, then check the gauge and record the pressure.\n"
        "We don't utilize the backup system prior to failover because it was initialized by operators "
        "using a very long system configuration validation pipeline verification module that exceeds twenty words.\n"
    )
    proc = audit_ste100(bad, mode="procedural")
    assert proc["passed"] is False
    assert proc["mode"] == "procedural"
    assert proc["max_sentence_words"] > 20
    rules = {v["rule"] for v in proc["violations"]}
    assert "sentence_too_long" in rules
    assert "unapproved_word" in rules
    assert "contraction" in rules
    assert "passive_voice" in rules
    assert "multi_instruction_bullet" in rules
    assert any(r["unapproved"] == "utilize" and r["approved"] == "use" for r in proc["approved_replacements"])

    good = "Open the main valve.\nCheck the pressure gauge.\nThe pump moves fuel to the tank."
    ok = audit_ste100(good, mode="descriptive")
    assert ok["passed"] is True
    assert ok["score"] >= 85.0


def test_ste100_context_gate_activates_only_in_appropriate_contexts() -> None:
    from eloquence_engine import audit_ste100, compose_human_blueprint, resolve_ste100_policy

    runbook_pol = resolve_ste100_policy(
        target_surface="docs_runbook",
        usage_domain="engineering_it",
        intent="instruct_guide",
        language="en",
    )
    assert runbook_pol["applicable"] is True
    assert runbook_pol["mode"] == "procedural"
    assert runbook_pol["tier"] == "strict_procedural"

    rfc_pol = resolve_ste100_policy(
        target_surface="rfc_adr_memo",
        usage_domain="engineering_it",
        intent="persuade_decide",
        language="en",
    )
    assert rfc_pol["applicable"] is True
    assert rfc_pol["mode"] == "descriptive"
    assert rfc_pol["tier"] == "ste_flavored_descriptive"

    speech_pol = resolve_ste100_policy(
        target_surface="speech",
        usage_domain="public_media",
        audience="conference_audience",
        intent="inspire_storytell",
        language="en",
    )
    assert speech_pol["applicable"] is False
    assert speech_pol["mode"] == "disabled"

    personal_pol = resolve_ste100_policy(
        target_surface="personal_note",
        usage_domain="personal_mentorship",
        audience="close_friend",
        language="en",
    )
    assert personal_pol["applicable"] is False
    assert personal_pol["mode"] == "disabled"

    uk_pol = resolve_ste100_policy(
        target_surface="docs_runbook",
        usage_domain="engineering_it",
        intent="instruct_guide",
        language="uk",
    )
    assert uk_pol["applicable"] is False
    assert uk_pol["mode"] == "disabled"

    skipped_speech = audit_ste100(
        "We don't utilize short sentences when telling a vivid stage story that inspires people.",
        mode="auto",
        target_surface="speech",
        usage_domain="public_media",
        intent="inspire_storytell",
        language="en",
        enforce_context_gate=True,
    )
    assert skipped_speech["passed"] is True
    assert skipped_speech["applicable"] is False
    assert skipped_speech["skipped"] is True

    bp = compose_human_blueprint(
        target_surface="docs_runbook",
        usage_domain="engineering_it",
        intent="instruct_guide",
        language="en",
    )
    assert bp["ste100_policy"]["applicable"] is True
    assert bp["ste100_policy"]["mode"] == "procedural"


def test_rhetorical_fsm_laws_and_deterministic_fuzzing() -> None:
    from eloquence_engine import audit_rhetorical_fsm, fuzz_rhetorical_transitions

    good_memo = (
        "# Decision: Add Idempotency Key\n\n"
        "We added a PostgreSQL idempotency key to stop duplicate webhook retries.\n\n"
        "Background: During the Tuesday failover, three payment workers replayed stale events.\n\n"
        "Evidence: Latency dropped from 420 ms to 19 ms across 12,000 requests.\n\n"
        "Because the unique constraint rejects duplicates at commit time, downstream workers stay idempotent.\n\n"
        "However, if table bloat grows, we risk lock contention during vacuum.\n\n"
        "Next step: Deploy the migration on Thursday at 10:00 UTC."
    )
    res = audit_rhetorical_fsm(good_memo, target_surface="rfc_adr_memo")
    assert res["passed"] is True
    assert len(res["laws"]) == 7
    assert all(law["passed"] for law in res["laws"])

    wire_res = audit_rhetorical_fsm('{"jsonrpc": "2.0", "id": 1}', is_machine_wire=True)
    assert wire_res["passed"] is False
    assert any(law["id"] == "LAW_07_WIRE_BOUNDARY_GUARD" and not law["passed"] for law in wire_res["laws"])

    f1 = fuzz_rhetorical_transitions(trials=64, seed=42)
    f2 = fuzz_rhetorical_transitions(trials=64, seed=42)
    assert f1 == f2
    assert f1["deadlocks"] == 0
    assert f1["invalid_jumps_rejected"] > 0


def test_pipeline_6_stage_chain_and_wire_bypass() -> None:
    from eloquence_engine import run_eloquence_chain

    wire = run_eloquence_chain('{"jsonrpc": "2.0", "method": "initialize", "id": 1}')
    assert wire["bypassed"] is True
    assert wire["stages_executed"] == ["wire_boundary_gate"]

    draft = (
        "Certainly! We need to utilize an idempotency key in order to stop duplicate webhooks.\n\n"
        "During failover, three workers replayed events. Latency fell from 420 ms to 19 ms.\n\n"
        "Because the database rejects duplicates at commit time, retries stay safe.\n\n"
        "Next step: Ship the migration on Thursday.\n\n"
        "I hope this helps!"
    )
    res = run_eloquence_chain(
        draft,
        audience="peer_colleague",
        intent="persuade_decide",
        target_surface="rfc_adr_memo",
        language="en",
    )
    assert res["bypassed"] is False
    assert res["stages_executed"] == [
        "wire_boundary_gate",
        "compose_blueprint",
        "deterministic_polish",
        "ste100_check",
        "rust_c_abi_audit",
        "rhetorical_fsm_and_receipt",
    ]
    assert len(res["receipt_sha256"]) == 64
    assert res["svg"].startswith("<svg")
    assert "Certainly!" not in res["polished_text"]
    assert "use an idempotency key to stop" in res["polished_text"]


def test_mcp_v2_3_0_tools_and_cli_subcommands() -> None:
    from eloquence_engine import __version__

    assert __version__ == "2.5.2"

    requests_payload = "\n".join(
        [
            json.dumps(
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}
            ),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}),
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {"name": "eloquence_ste100", "arguments": {"text": "Use the valve."}},
                }
            ),
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "tools/call",
                    "params": {"name": "nonexistent_tool", "arguments": {}},
                }
            ),
            json.dumps({"jsonrpc": "2.0", "id": 6, "method": "unknown/method"}),
        ]
    )
    proc = subprocess.run(
        [sys.executable, "-m", "eloquence_engine.cli", "mcp"],
        input=requests_payload + "\n",
        capture_output=True,
        text=True,
        timeout=15,
        shell=False,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    responses = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    assert len(responses) == 6
    assert responses[0]["result"]["protocolVersion"] == "2025-11-25"
    assert responses[0]["result"]["serverInfo"]["version"] == "2.3.1"
    assert responses[1]["result"] == {}
    assert len(responses[2]["result"]["tools"]) == 11
    assert responses[3]["result"]["isError"] is False
    assert responses[4]["result"]["isError"] is True
    assert responses[5]["error"]["code"] == -32601

    for args in (
        ["ste100", "--text", "Open the valve.", "--json"],
        ["fsm", "--text", "Decision: Ship it. Evidence: 19 ms. Next step: Deploy.", "--json"],
        ["chain", "--text", "Certainly! Use the valve. I hope this helps!", "--json"],
        ["rules", "--surface", "rfc_adr_memo", "--json"],
    ):
        cli_res = subprocess.run(
            [sys.executable, "-m", "eloquence_engine.cli", *args],
            capture_output=True,
            text=True,
            timeout=15,
            shell=False,
            check=False,
        )
        assert cli_res.returncode == 0, cli_res.stderr
        assert isinstance(json.loads(cli_res.stdout), dict)


def test_universal_rhetorical_rules_registry_and_selection() -> None:
    from eloquence_engine import (
        UNIVERSAL_RHETORICAL_RULES,
        audit_rhetorical_rules,
        select_applicable_rules,
        verify_semantic_preservation,
    )

    assert len(UNIVERSAL_RHETORICAL_RULES) >= 60
    families = {r.family for r in UNIVERSAL_RHETORICAL_RULES}
    assert len(families) == 12

    selected = select_applicable_rules(
        target_surface="speech",
        audience="conference_audience",
        intent="inspire_storytell",
        language="en",
    )
    assert len(selected) >= 5
    assert all("rule_id" in item and "axiom" in item for item in selected)
    assert callable(audit_rhetorical_rules)
    assert callable(verify_semantic_preservation)


def test_rhetorical_rules_detectors_protect_terms_and_preservation() -> None:
    from eloquence_engine import (
        audit_human_presentation,
        audit_rhetorical_rules,
        polish_prose,
        verify_semantic_preservation,
    )

    slop = (
        "Why didn't you fix the fast, reliable, and scalable gateway? "
        "Experts agree this is the best-in-class solution.\n\n"
        "- **Speed:** Fast execution.\n"
        "- **Scale:** High throughput.\n"
        "- **Trust:** Zero errors.\n\n"
        "In conclusion, it is clear that this works."
    )
    rule_rep = audit_rhetorical_rules(slop, target_surface="article", intent="inform_explain", language="en")
    assert rule_rep["passed"] is False
    triggered = {f["rule"] for f in rule_rep["findings"]}
    assert "rule_of_three_padding" in triggered
    assert "weasel_vague_attribution" in triggered
    assert "bold_lead_in_bullet_monotony" in triggered
    assert "sycophantic_wrapup_closer" in triggered
    assert "superlative_without_proof" in triggered

    protected_text = "We delve into the game-changer architecture for 19 ms latency."
    rep_unprotected = audit_human_presentation(protected_text, target_surface="article", language="en")
    rep_protected = audit_human_presentation(
        protected_text,
        target_surface="article",
        language="en",
        protect_terms=("delve", "game-changer"),
    )
    assert rep_unprotected["metrics"]["ai_slop_hits"] >= 2
    assert rep_protected["metrics"]["ai_slop_hits"] == 0

    pol_protected = polish_prose(protected_text, language="en", protect_terms=("delve", "game-changer"))
    assert "delve" in pol_protected.text
    assert "game-changer" in pol_protected.text

    orig = "The worker never dropped `auth_token` and cut latency from 420 ms to 19 ms (37.4%)."
    good_edit = "The worker never dropped `auth_token`; latency dropped from 420 ms to 19 ms (37.4%)."
    bad_edit = "The worker dropped the token; latency improved to 40%."
    assert verify_semantic_preservation(orig, good_edit)["preserved"] is True
    bad_pres = verify_semantic_preservation(orig, bad_edit)
    assert bad_pres["preserved"] is False
    assert bad_pres["missing_numbers"]
    assert bad_pres["missing_negations"]
    assert bad_pres["missing_code_spans"]


def test_mcp_eloquence_rules_tool_call() -> None:
    payload = "\n".join(
        [
            json.dumps(
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}
            ),
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "eloquence_rules",
                        "arguments": {"target_surface": "rfc_adr_memo", "text": "In conclusion, utilize X."},
                    },
                }
            ),
        ]
    )
    proc = subprocess.run(
        [sys.executable, "-m", "eloquence_engine.cli", "mcp"],
        input=payload + "\n",
        capture_output=True,
        text=True,
        timeout=15,
        shell=False,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    resps = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
    assert resps[1]["result"]["isError"] is False
    tool_data = json.loads(resps[1]["result"]["content"][0]["text"])
    assert len(tool_data["applicable_rules"]) >= 5
    assert "rule_audit" in tool_data
