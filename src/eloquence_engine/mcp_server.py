"""Zero-dependency stdio JSON-RPC 2.0 MCP server for `eloquence-engine v2.0.0`."""

from __future__ import annotations

import json
import sys
from typing import Any

from .auditor import audit_human_presentation
from .composer import compose_human_blueprint
from .locales import list_supported_locales
from .polisher import polish_prose
from .rust_bridge import benchmark_backends
from .taxonomy import get_taxonomy_catalog

_TOOLS = [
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
        "description": "Audit human-facing prose with the Rust C-ABI multilingual cadence, slop, jargon, and euphony scanner.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "target_surface": {"type": "string", "default": "ai_chat_response"},
                "audience": {"type": "string", "default": "peer_colleague"},
                "intent": {"type": "string", "default": "inform_explain"},
                "language": {"type": "string", "default": "auto"},
            },
            "required": ["text"],
        },
    },
    {
        "name": "eloquence_polish",
        "description": "Deterministically strip AI-slop openers and sycophantic closers while preserving code fences.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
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
        "name": "eloquence_benchmark",
        "description": "Benchmark Rust C-ABI vs pure Python prose analysis speed.",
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
        return audit_human_presentation(
            str(args.get("text", "")),
            target_surface=str(args.get("target_surface", "ai_chat_response")),
            audience=str(args.get("audience", "peer_colleague")),
            intent=str(args.get("intent", "inform_explain")),
            language=str(args.get("language", "auto")),
        )
    if name == "eloquence_polish":
        return polish_prose(
            str(args.get("text", "")),
            language=str(args.get("language", "auto")),
        ).to_dict()
    if name == "eloquence_locales":
        return {"locales": list_supported_locales()}
    if name == "eloquence_catalog":
        return get_taxonomy_catalog()
    if name == "eloquence_benchmark":
        return benchmark_backends(iterations=int(args.get("iterations", 200)))
    return {"error": f"Unknown tool: {name}"}


def run_stdio_server() -> None:
    """Serve JSON-RPC 2.0 MCP requests on stdin/stdout."""
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}
        if method == "initialize":
            result: Any = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "eloquence-engine-mcp", "version": "2.0.0"},
            }
        elif method == "tools/list":
            result = {"tools": _TOOLS}
        elif method == "tools/call":
            out = _dispatch_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}
        else:
            result = {}
        if req_id is not None:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": req_id, "result": result}) + "\n")
            sys.stdout.flush()
