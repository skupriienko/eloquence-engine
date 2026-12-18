"""CLI for `eloquence-engine v2.3.0` (`plan`, `audit`, `polish`, `ste100`, `fsm`, `chain`, `svg`, `locales`, `catalog`, `rules`, `benchmark`, `mcp`)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .auditor import audit_human_presentation
from .composer import compose_human_blueprint
from .fsm import audit_rhetorical_fsm
from .locales import list_supported_locales
from .pipeline import run_eloquence_chain
from .polisher import polish_prose
from .rules import audit_rhetorical_rules, select_applicable_rules, verify_semantic_preservation
from .rust_bridge import benchmark_backends
from .ste100 import audit_ste100
from .svg import render_scorecard_svg
from .taxonomy import get_taxonomy_catalog


def _read_text_or_file(text: str, file_path: Path | None) -> str:
    if file_path and not text:
        return file_path.expanduser().resolve().read_text(encoding="utf-8")
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="eloquence-engine",
        description="Universal Python + Pure-Safe-Rust Human Presentation & Rhetoric Engine",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Compose a human-presentation blueprint")
    p_plan.add_argument("--audience", default="peer_colleague")
    p_plan.add_argument("--intent", default="inform_explain")
    p_plan.add_argument("--domain", default="engineering_it")
    p_plan.add_argument("--target", default="ai_chat_response")
    p_plan.add_argument("--mode", default="write")
    p_plan.add_argument("--language", default="auto")
    p_plan.add_argument("--json", action="store_true")

    p_audit = sub.add_parser("audit", help="Audit prose with Pure-Safe-Rust scanner")
    p_audit.add_argument("--text", default="")
    p_audit.add_argument("--file", type=Path, default=None)
    p_audit.add_argument("--target", default="ai_chat_response")
    p_audit.add_argument("--audience", default="peer_colleague")
    p_audit.add_argument("--intent", default="inform_explain")
    p_audit.add_argument("--language", default="auto")
    p_audit.add_argument("--style-registry", default="")
    p_audit.add_argument("--branch", default="")
    p_audit.add_argument("--force-python", action="store_true")
    p_audit.add_argument("--json", action="store_true")

    p_pol = sub.add_parser("polish", help="Deterministically strip AI-slop openers/closers")
    p_pol.add_argument("--text", default="")
    p_pol.add_argument("--file", type=Path, default=None)
    p_pol.add_argument("--language", default="auto")
    p_pol.add_argument("--replace-jargon", action="store_true")
    p_pol.add_argument("--json", action="store_true")

    p_ste = sub.add_parser("ste100", help="Verify English prose against ASD-STE100 Issue 9 rules")
    p_ste.add_argument("--text", default="")
    p_ste.add_argument("--file", type=Path, default=None)
    p_ste.add_argument("--mode", default="auto", choices=["auto", "procedural", "descriptive"])
    p_ste.add_argument("--target", default="docs_runbook")
    p_ste.add_argument("--domain", default="engineering_it")
    p_ste.add_argument("--audience", default="peer_colleague")
    p_ste.add_argument("--intent", default="instruct_guide")
    p_ste.add_argument("--language", default="auto")
    p_ste.add_argument("--enforce-context-gate", action="store_true")
    p_ste.add_argument("--json", action="store_true")

    p_fsm = sub.add_parser("fsm", help="Evaluate prose against the 7-Law Rhetorical FSM")
    p_fsm.add_argument("--text", default="")
    p_fsm.add_argument("--file", type=Path, default=None)
    p_fsm.add_argument("--target", default="rfc_adr_memo")
    p_fsm.add_argument("--json", action="store_true")

    p_chain = sub.add_parser("chain", help="Run the 6-stage deterministic eloquence pipeline")
    p_chain.add_argument("--text", default="")
    p_chain.add_argument("--file", type=Path, default=None)
    p_chain.add_argument("--audience", default="peer_colleague")
    p_chain.add_argument("--intent", default="inform_explain")
    p_chain.add_argument("--domain", default="engineering_it")
    p_chain.add_argument("--target", default="ai_chat_response")
    p_chain.add_argument("--language", default="auto")
    p_chain.add_argument("--json", action="store_true")

    p_svg = sub.add_parser("svg", help="Render an SVG audit scorecard")
    p_svg.add_argument("--text", default="")
    p_svg.add_argument("--file", type=Path, default=None)
    p_svg.add_argument("--target", default="ai_chat_response")
    p_svg.add_argument("--language", default="auto")

    p_loc = sub.add_parser("locales", help="List supported built-in and custom locales")
    p_loc.add_argument("--json", action="store_true")

    p_cat = sub.add_parser("catalog", help="Show unified 7-axis taxonomy catalog")
    p_cat.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Pure-Safe-Rust worker vs pure Python")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    p_rules = sub.add_parser(
        "rules", help="Select universal rhetorical rules, audit rules, or verify semantic preservation"
    )
    p_rules.add_argument("--surface", default="ai_chat_response")
    p_rules.add_argument("--intent", default="inform_explain")
    p_rules.add_argument("--domain", default="engineering_it")
    p_rules.add_argument("--audience", default="peer_colleague")
    p_rules.add_argument("--language", default="auto")
    p_rules.add_argument("--family", default="")
    p_rules.add_argument("--text", default="")
    p_rules.add_argument("--file", type=Path, default=None)
    p_rules.add_argument("--preserve-against", default="")
    p_rules.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server")

    args = parser.parse_args(argv)

    if args.command == "plan":
        res = compose_human_blueprint(
            audience=args.audience,
            intent=args.intent,
            usage_domain=args.domain,
            target_surface=args.target,
            task_mode=args.mode,
            language=args.language,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "audit":
        txt = _read_text_or_file(args.text, args.file)
        res = audit_human_presentation(
            txt,
            target_surface=args.target,
            audience=args.audience,
            intent=args.intent,
            language=args.language,
            force_python=args.force_python,
            style_registry_path=args.style_registry or None,
            branch=args.branch,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1

    if args.command == "polish":
        txt = _read_text_or_file(args.text, args.file)
        pol = polish_prose(txt, language=args.language, replace_jargon=args.replace_jargon)
        if args.json:
            print(json.dumps(pol.to_dict(), indent=2, ensure_ascii=False))
        else:
            print(pol.text)
        return 0

    if args.command == "ste100":
        txt = _read_text_or_file(args.text, args.file)
        res = audit_ste100(
            txt,
            mode=args.mode,
            target_surface=args.target,
            usage_domain=args.domain,
            audience=args.audience,
            intent=args.intent,
            language=args.language,
            enforce_context_gate=args.enforce_context_gate,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1

    if args.command == "fsm":
        txt = _read_text_or_file(args.text, args.file)
        res = audit_rhetorical_fsm(txt, target_surface=args.target)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1

    if args.command == "chain":
        txt = _read_text_or_file(args.text, args.file)
        res = run_eloquence_chain(
            txt,
            audience=args.audience,
            intent=args.intent,
            usage_domain=args.domain,
            target_surface=args.target,
            language=args.language,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.command == "svg":
        txt = _read_text_or_file(args.text, args.file)
        rep = audit_human_presentation(txt, target_surface=args.target, language=args.language)
        print(render_scorecard_svg(rep))
        return 0

    if args.command == "locales":
        print(json.dumps(list_supported_locales(), indent=2, ensure_ascii=False))
        return 0

    if args.command == "catalog":
        print(json.dumps(get_taxonomy_catalog(), indent=2, ensure_ascii=False))
        return 0

    if args.command == "benchmark":
        print(json.dumps(benchmark_backends(iterations=args.iterations), indent=2, ensure_ascii=False))
        return 0

    if args.command == "rules":
        txt = _read_text_or_file(args.text, args.file)
        out_payload: dict[str, object] = {
            "applicable_rules": select_applicable_rules(
                target_surface=args.surface,
                audience=args.audience,
                intent=args.intent,
                usage_domain=args.domain,
                language=args.language,
                family=args.family,
            )
        }
        if txt:
            out_payload["rule_audit"] = audit_rhetorical_rules(
                txt,
                target_surface=args.surface,
                intent=args.intent,
                language=args.language,
            )
            if args.preserve_against:
                out_payload["preservation"] = verify_semantic_preservation(args.preserve_against, txt)
        print(json.dumps(out_payload, indent=2, ensure_ascii=False))
        return 0

    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
