# eloquence-engine — Architecture

## 1. Architectural Overview

`eloquence-engine` (`v2.5.2`) is a zero-dependency, dual-plane prose linter, polisher, and rhetorical verifier for human-facing text. It separates deterministic byte-level UTF-8 and unspaced-CJK scanning inside a Pure Safe Rust worker (`eloquence-rs --worker`, `#![forbid(unsafe_code)]`) from a Python 3.10+ 7-axis rhetorical control plane (`src/eloquence_engine/`).

The engine strips AI filler deterministically outside fenced code blocks while honoring `protect_terms`, gates English technical specifications with context-aware `ASD-STE100` rules, verifies 7 rhetorical state-machine laws, and serves 11 tools over stdio JSON-RPC 2.0 MCP—with zero runtime dependencies, zero GPU, and zero external API keys.

## 2. Dual-Plane Pipeline Diagram

```text
+-----------------------------------------------------------------------------+
|                         CONTROL PLANE (Python 3.10+)                        |
|                                                                             |
|  Raw Draft + 7-Axis Context (audience, intent, domain, surface, language)   |
|                                     |                                       |
|                                     v                                       |
|  [pipeline.py]  Wire-Format Gate (skip JSON-RPC / Protobuf / SQL / Binary)  |
|                                     |                                       |
|                                     v                                       |
|  [composer.py] + [taxonomy.py]  Resolve 7-axis blueprint & ste100_policy    |
|                                     |                                       |
|                                     v                                       |
|  [polisher.py]  Strip AI filler & jargon outside code fences (protect_terms)|
|                                     |                                       |
|         +---------------------------+---------------------------+           |
|         v                                                       v           |
|  [ste100.py]  Context-Gated ASD-STE100                  [locales.py]        |
|  (strict procedural / descriptive / skipped)            10+ LocalePacks     |
|         |                                               (Latin/Cyr/AR/CJK)  |
|         +---------------------------+---------------------------+           |
|                                     v                                       |
|  [rust_bridge.py] -> [rust_core / eloquence-rs --worker]                    |
|  O(N) Pure-Safe-Rust scalar scanner (exact 1:1 Python fallback if unbuilt)  |
|                                     |                                       |
|         +---------------------------+---------------------------+           |
|         v                           v                           v           |
|  [rules.py]                 [auditor.py]                [fsm.py]            |
|  62 rhetorical rules        Cadence, burstiness &       7-Law Rhetorical    |
|  across 12 families         semantic preservation       FSM evaluation      |
|         |                           |                           |           |
|         +---------------------------+---------------------------+           |
|                                     v                                       |
|  [svg.py]     Light-atelier SVG scorecard + SHA-256 verification receipt    |
|  [cli.py] / [mcp_server.py]  CLI binary + 11-tool Stdio MCP server          |
+-----------------------------------------------------------------------------+
```

## 3. Source Module Map (`src/eloquence_engine/`)

| Module | Primary Responsibility | Key Contracts / Guarantees |
| :--- | :--- | :--- |
| `pipeline.py` | 6-stage `run_eloquence_chain()` orchestrator | Bypass wire formats; mints SHA-256 receipt |
| `composer.py` | 7-axis `compose_human_blueprint()` planner | Emits surface-appropriate rhetorical & `ste100_policy` |
| `taxonomy.py` | Catalog of `17+1` surfaces, audiences, intents, domains | Single source of truth for CLI, API, and MCP |
| `polisher.py` | Deterministic `polish_prose()` filler & jargon remover | Preserves fenced code blocks and `protect_terms` |
| `ste100.py` | Context-gated `audit_ste100()` Issue 9 checker | Skips non-English and oratorical surfaces (`skipped=True`) |
| `locales.py` | 10+ built-in `LocalePack`s + `register_locale_pack()` | Latin, Cyrillic, Arabic, and unspaced CJK coverage |
| `rules.py` | 62 universal rhetorical rules across 12 families | Includes anti-slop and semantic preservation checks |
| `auditor.py` | Prose scoring, cadence variance, and slop auditing | Deterministic `[0.0, 100.0]` scoring |
| `fsm.py` | 7-Law Rhetorical Finite State Machine | Enforces structural flow before pass receipt |
| `rust_bridge.py` | Subprocess/worker bridge to `eloquence-rs --worker` | Transparent 1:1 parity fallback to pure Python |
| `rust_core/` | Packaged Rust parity module & type stubs | Zero `unsafe` (`#![forbid(unsafe_code)]`) |
| `svg.py` | Pure-string light-atelier SVG scorecard generator | Zero external plotting dependencies |
| `cli.py` | CLI entrypoint (`eloquence-engine`) | `plan`, `audit`, `polish`, `ste100`, `fsm`, `chain`, `svg`, `mcp` |
| `mcp_server.py` | Stdio JSON-RPC 2.0 MCP server (11 tools) | Bounded line framing; stdout reserved for JSON-RPC |

## 4. Core Design Invariants

1. **Zero Runtime Dependencies**: `pyproject.toml` declares `dependencies = []`; runs purely on Python 3.10+ stdlib.
2. **Code-Fence & Term Protection**: `polisher.py` never rewrites inside fenced code blocks and preserves caller-specified `protect_terms`.
3. **Context-Gated Precision**: `ste100.py` enforces strict `<=20` word sentences only on procedural English runbooks and skips speeches, narratives, and non-English prose so cadence burstiness stays intact.
4. **Mutation-Tested Polish & STE-100 Gates**: `pyproject.toml` configures `mutmut` on `src/eloquence_engine/polisher.py` and `src/eloquence_engine/ste100.py` to guarantee test sensitivity.
5. **1:1 Rust/Python Parity**: `eloquence-rs --worker` and the pure-Python fallback produce identical scalar metrics across Latin, Cyrillic, Arabic, and CJK scripts.

## 5. AIAG-VDA FMEA (Failure Mode and Effects Analysis)

| ID | Failure Mode | Potential Effect | S | O | D | RPN | Mitigation & Control |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| F1 | `eloquence-rs` binary missing on target host | Higher CPU latency on large documents | 3 | 4 | 1 | 12 | `rust_bridge.py` falls back seamlessly to 1:1 pure Python |
| F2 | STE-100 applied to speech or non-English draft | Flattened voice and broken native syntax | 6 | 3 | 1 | 18 | `resolve_ste100_policy()` + `enforce_context_gate=True` returns `skipped=True` |
| F3 | Filler stripping deletes domain term or code | Corrupted technical accuracy | 8 | 2 | 2 | 32 | Fence isolation + `protect_terms` + semantic preservation check |
| F4 | Machine wire payload (`JSON-RPC`/`SQL`) passed | Invalid rejection or altered wire bytes | 8 | 2 | 1 | 16 | Wire-format bypass gate at start of `pipeline.py` |
| F5 | Unspaced CJK miscounted as 1 word | Skewed sentence-length & cadence score | 5 | 3 | 2 | 30 | Script-aware scalar scanner in `eloquence-rs` and `locales.py` |
| F6 | Oversized MCP stdio JSON-RPC line | Memory spike or stalled agent loop | 6 | 2 | 2 | 24 | Bounded stdio framing in `mcp_server.py` |

## 6. Verification & Quality Gates

- **Rust Worker Tests**: `cargo test --manifest-path rust/Cargo.toml --release`
- **Python Lint & Strict Typing**: `ruff check src tests examples && mypy --strict src/eloquence_engine`
- **Test Suite**: `pytest -W error` (with Hypothesis property-based tests)
- **Mutation Testing**: `mutmut` targeting `polisher.py` and `ste100.py`
- **Related Specifications**: `docs/spec.md`, `docs/ARCHITECTURE_AND_RATIONALE.md`, `docs/SPECIFICATION_AND_LIMITATIONS.md`, `docs/COMPETITIVE_RESEARCH.md`

## 7. Multi-Script & Context-Gating Matrix

`locales.py` provides built-in `LocalePack` definitions across Latin, Cyrillic, Arabic, and unspaced CJK scripts (`en`, `uk`, `es`, `fr`, `de`, `pt`, `it`, `ja`, `zh`, `ar`), plus runtime extension via `register_locale_pack()`.

| Surface Category | Example Surfaces | `ASD-STE100` Tier | Cadence & Anti-Slop |
| :--- | :--- | :--- | :--- |
| Procedural English Ops | `docs_runbook` + `instruct_guide` | Strict (`<=20` words/sentence) | Active |
| Technical Specifications | `rfc_adr_memo`, `github_readme`, `research` | Descriptive (`<=25` words/sentence) | Active |
| Oratorical & Narrative | `speech`, `presentation`, `book`, `article` | Disabled (`skipped=True`) | Active (preserves burstiness) |
| Non-English Locales | `uk`, `es`, `fr`, `de`, `pt`, `it`, `ja`, `zh`, `ar` | Disabled (`skipped=True`) | Locale-specific slop rules |
| Machine Wire Formats | `JSON-RPC`, `Protobuf`, `SQL DDL`, binary | Bypassed | Bypassed |

This separation ensures strict technical clarity never flattens creative or spoken rhetoric and never corrupts non-English syntax or wire protocols.

## 8. MCP Tool Surface & Stdio Contract

`mcp_server.py` exposes 11 JSON-RPC 2.0 tools over stdio with bounded line framing and zero stdout logging:

- **Core Pipeline**: `eloquence_plan`, `eloquence_audit`, `eloquence_polish`, `eloquence_ste100`, `eloquence_fsm`, `eloquence_chain`
- **Catalog & Diagnostics**: `eloquence_svg`, `eloquence_locales`, `eloquence_catalog`, `eloquence_benchmark`, `eloquence_rules`
- **Safety Boundary**: Wire-format payloads (`JSON-RPC`, `Protobuf`, `SQL DDL`) are bypassed before polishing so agent transports stay byte-exact.
