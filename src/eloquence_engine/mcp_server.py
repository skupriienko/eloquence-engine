"""Zero-dependency stdio JSON-RPC 2.0 MCP server for `eloquence-engine v2.3.0`."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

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

_SUPPORTED_PROTOCOL_VERSIONS: tuple[str, ...] = (
    "2024-11-05",
    "2025-03-26",
    "2025-06-18",
    "2025-11-25",
    "2026-07-28",
)
_MAX_LINE_BYTES = 4_194_304

_TOOLS: list[dict[str, Any]] = [
    {
        "name": "eloquence_plan",
        "description": "Compose a context-aware human presentation blueprint across 7 eloquence axes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "audience": {"type": "string", "default": "peer_colleague"},
                "intent": {"type": "string", "default": "inform_explain"},
                "usage_domain": {"type": "string", "default": "engineering_it"},
                "target_surface": {"type": "string", "default": "ai_chat_response"},
                "task_mode": {"type": "string", "default": "write"},
                "language": {"type": "string", "default": "auto"},
            },
        },
    },
    {
        "name": "eloquence_audit",
        "description": "Audit human-facing prose with the Pure-Safe-Rust multilingual cadence, slop, jargon, readability, and euphony scanner.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "target_surface": {"type": "string", "default": "ai_chat_response"},
                "audience": {"type": "string", "default": "peer_colleague"},
                "intent": {"type": "string", "default": "inform_explain"},
                "language": {"type": "string", "default": "auto"},
                "style_registry_path": {"type": "string", "default": ""},
                "branch": {"type": "string", "default": ""},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_polish",
        "description": "Deterministically strip AI-slop openers/closers and optional safe jargon while preserving code fences.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "language": {"type": "string", "default": "auto"},
                "replace_jargon": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_ste100",
        "description": "Verify English technical prose against ASD-STE100 Issue 9 controlled-language rules with optional 7-axis context gating.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "mode": {"type": "string", "default": "auto", "enum": ["auto", "procedural", "descriptive"]},
                "target_surface": {"type": "string", "default": "docs_runbook"},
                "usage_domain": {"type": "string", "default": "engineering_it"},
                "audience": {"type": "string", "default": "peer_colleague"},
                "intent": {"type": "string", "default": "instruct_guide"},
                "language": {"type": "string", "default": "auto"},
                "enforce_context_gate": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_fsm",
        "description": "Evaluate prose against the 7-Law Rhetorical Finite State Machine.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "target_surface": {"type": "string", "default": "rfc_adr_memo"},
                "is_machine_wire": {"type": "boolean", "default": False},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_chain",
        "description": "Run the 6-stage deterministic eloquence pipeline with wire-boundary gating and SHA-256 receipt.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "audience": {"type": "string", "default": "peer_colleague"},
                "intent": {"type": "string", "default": "inform_explain"},
                "usage_domain": {"type": "string", "default": "engineering_it"},
                "target_surface": {"type": "string", "default": "ai_chat_response"},
                "language": {"type": "string", "default": "auto"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_svg",
        "description": "Audit prose and render a crisp light-atelier SVG scorecard.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "target_surface": {"type": "string", "default": "ai_chat_response"},
                "language": {"type": "string", "default": "auto"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_locales",
        "description": "List supported built-in and custom-registered language packs.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "eloquence_catalog",
        "description": "Return the full 7-axis global taxonomy catalog.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "eloquence_rules",
        "description": "Select applicable universal rhetorical rules, audit structural rule violations, or verify semantic preservation.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_surface": {"type": "string", "default": "ai_chat_response"},
                "audience": {"type": "string", "default": "peer_colleague"},
                "intent": {"type": "string", "default": "inform_explain"},
                "usage_domain": {"type": "string", "default": "engineering_it"},
                "language": {"type": "string", "default": "auto"},
                "family": {"type": "string", "default": ""},
                "text": {"type": "string", "default": ""},
                "original_text": {"type": "string", "default": ""},
                "protect_terms": {"type": "array", "items": {"type": "string"}},
            },
        },
    },
    {
        "name": "eloquence_benchmark",
        "description": "Benchmark Pure-Safe-Rust worker vs pure Python prose analysis speed.",
        "inputSchema": {
            "type": "object",
            "properties": {"iterations": {"type": "integer", "default": 200}},
        },
    },
]


def _dispatch_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "eloquence_plan":
        return compose_human_blueprint(
            audience=str(args.get("audience", "peer_colleague")),
            intent=str(args.get("intent", "inform_explain")),
            usage_domain=str(args.get("usage_domain", "engineering_it")),
            target_surface=str(args.get("target_surface", "ai_chat_response")),
            task_mode=str(args.get("task_mode", "write")),
            language=str(args.get("language", "auto")),
        )
    if name == "eloquence_audit":
        reg = str(args.get("style_registry_path", "")).strip() or None
        return audit_human_presentation(
            str(args.get("text", "")),
            target_surface=str(args.get("target_surface", "ai_chat_response")),
            audience=str(args.get("audience", "peer_colleague")),
            intent=str(args.get("intent", "inform_explain")),
            language=str(args.get("language", "auto")),
            style_registry_path=reg,
            branch=str(args.get("branch", "")),
        )
    if name == "eloquence_polish":
        return polish_prose(
            str(args.get("text", "")),
            language=str(args.get("language", "auto")),
            replace_jargon=bool(args.get("replace_jargon", False)),
        ).to_dict()
    if name == "eloquence_ste100":
        return audit_ste100(
            str(args.get("text", "")),
            mode=str(args.get("mode", "auto")),
            target_surface=str(args.get("target_surface", "docs_runbook")),
            usage_domain=str(args.get("usage_domain", "engineering_it")),
            audience=str(args.get("audience", "peer_colleague")),
            intent=str(args.get("intent", "instruct_guide")),
            language=str(args.get("language", "auto")),
            enforce_context_gate=bool(args.get("enforce_context_gate", False)),
        )
    if name == "eloquence_fsm":
        return audit_rhetorical_fsm(
            str(args.get("text", "")),
            target_surface=str(args.get("target_surface", "rfc_adr_memo")),
            is_machine_wire=bool(args.get("is_machine_wire", False)),
        )
    if name == "eloquence_chain":
        enable_ste = args.get("enable_ste100")
        return run_eloquence_chain(
            str(args.get("text", "")),
            audience=str(args.get("audience", "peer_colleague")),
            intent=str(args.get("intent", "inform_explain")),
            usage_domain=str(args.get("usage_domain", "engineering_it")),
            target_surface=str(args.get("target_surface", "ai_chat_response")),
            language=str(args.get("language", "auto")),
            enable_ste100=bool(enable_ste) if enable_ste is not None else None,
        )
    if name == "eloquence_svg":
        rep = audit_human_presentation(
            str(args.get("text", "")),
            target_surface=str(args.get("target_surface", "ai_chat_response")),
            language=str(args.get("language", "auto")),
        )
        return {"svg": render_scorecard_svg(rep), "score": rep["score"], "passed": rep["passed"]}
    if name == "eloquence_locales":
        return {"locales": list_supported_locales()}
    if name == "eloquence_catalog":
        return get_taxonomy_catalog()
    if name == "eloquence_rules":
        txt = str(args.get("text", ""))
        orig = str(args.get("original_text", ""))
        protect = [str(t) for t in (args.get("protect_terms") or [])]
        res: dict[str, Any] = {
            "applicable_rules": select_applicable_rules(
                target_surface=str(args.get("target_surface", "ai_chat_response")),
                audience=str(args.get("audience", "peer_colleague")),
                intent=str(args.get("intent", "inform_explain")),
                usage_domain=str(args.get("usage_domain", "engineering_it")),
                language=str(args.get("language", "auto")),
                family=str(args.get("family", "")),
            )
        }
        if txt:
            res["rule_audit"] = audit_rhetorical_rules(
                txt,
                target_surface=str(args.get("target_surface", "ai_chat_response")),
                intent=str(args.get("intent", "inform_explain")),
                language=str(args.get("language", "auto")),
                protect_terms=protect,
            )
        if orig and txt:
            res["preservation"] = verify_semantic_preservation(orig, txt)
        return res
    if name == "eloquence_benchmark":
        return benchmark_backends(iterations=int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool: {name}")


def _negotiate_protocol(requested: object) -> str:
    if isinstance(requested, str) and requested in _SUPPORTED_PROTOCOL_VERSIONS:
        return requested
    return _SUPPORTED_PROTOCOL_VERSIONS[-1]


def _read_bounded_line(stream: TextIO, max_bytes: int = _MAX_LINE_BYTES) -> tuple[str, bool]:
    """Read one line bounded by max_bytes without OOM on unbounded lines."""
    chunk = stream.readline(max_bytes + 1)
    if not chunk:
        return "", False
    if not chunk.endswith("\n") and len(chunk) > max_bytes:
        while True:
            rest = stream.readline(65536)
            if not rest or rest.endswith("\n"):
                break
        return "", True
    if len(chunk.rstrip("\r\n").encode("utf-8")) > max_bytes:
        return "", True
    return chunk, False


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    """Serve JSON-RPC 2.0 MCP requests on stdin/stdout."""
    inp = stdin if stdin is not None else sys.stdin
    out = stdout if stdout is not None else sys.stdout
    while True:
        raw_line, too_long = _read_bounded_line(inp)
        if too_long:
            err = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": f"Request line exceeds {_MAX_LINE_BYTES} bytes"},
            }
            out.write(json.dumps(err, ensure_ascii=False) + "\n")
            out.flush()
            continue
        if not raw_line:
            break
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        req_id = req.get("id")
        method = str(req.get("method", ""))
        params = req.get("params") or {}

        response: dict[str, Any] | None = None
        if method == "initialize":
            proto = _negotiate_protocol(params.get("protocolVersion"))
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": proto,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "eloquence-engine-mcp", "version": "2.3.1"},
                },
            }
        elif method == "ping":
            response = {"jsonrpc": "2.0", "id": req_id, "result": {}}
        elif method == "tools/list":
            response = {"jsonrpc": "2.0", "id": req_id, "result": {"tools": _TOOLS}}
        elif method == "tools/call":
            tool_name = str(params.get("name", ""))
            tool_args = dict(params.get("arguments") or {})
            try:
                out_data = _dispatch_tool(tool_name, tool_args)
                is_err = False
            except (KeyError, ValueError, TypeError) as exc:
                out_data = {"error": str(exc)}
                is_err = True
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(out_data, ensure_ascii=False)}],
                    "isError": is_err,
                },
            }
        elif method.startswith("notifications/"):
            response = None
        else:
            response = {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }

        if req_id is not None and response is not None:
            out.write(json.dumps(response, ensure_ascii=False) + "\n")
            out.flush()
