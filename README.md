# eloquence-engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Rust: 2021 cdylib](https://img.shields.io/badge/rust-cdylib%20%2B%20std-orange.svg)](rust/Cargo.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-0%20(pure%20stdlib)-10b981.svg)](#installation)
[![Locales: 10+ Extensible](https://img.shields.io/badge/locales-10%2B%20extensible-6366f1.svg)](#multilingual-localepack-registry)

> **Universal Human-Presentation, Rhetorical Ergonomics & Anti-Slop Engine (`v2.1.0`)**  
> Transform raw AI, LLM, and technical drafts into clear, audience-calibrated, zero-slop human communication across **8 usage domains**, **8 audience archetypes**, **8 intents**, **16 target surfaces**, **8 classical + meta rhetorical canons**, and **10+ languages** (including Latin, Cyrillic, Arabic, and unspaced CJK) — powered by a **zero-dependency Rust `cdylib` (`< 90 us`)** with a 1:1 pure-Python fallback.

---

## Architecture & Visual Pipeline

### 1. 7-Axis Human Presentation & Rust C-ABI Pipeline

```mermaid
flowchart TD
    IN["Raw Draft or Context Tuple (Domain, Audience, Intent, Surface)"] --> GATE{"Human-Read Output?"}
    GATE -->|"No (JSON-RPC / Protobuf / SQL / Binary)"| SKIP["Bypass Engine (Preserve Wire Format)"]
    GATE -->|"Yes (Humans Only)"| AXES["Resolve 7 Axes (Domain, Audience, Intent, Surface, Canon, Pillar, Framing)"]
    AXES --> COMP["compose_human_blueprint() (Hook, Structure, Ergonomics, Evidence -> Mechanism -> Takeaway)"]
    COMP --> POLISH["polish_prose() (Strip Openers/Closers, Preserve Frontmatter & Code Fences)"]
    POLISH --> RUST["Rust C-ABI Scalar Scanner (libeloquence_rs.so, O(N) Single-Pass UTF-8 + CJK)"]
    RUST --> AUDIT["audit_human_presentation() (Score, Cognitive Load, Line Diagnostics)"]
    AUDIT -->|"Pass >= 75.0"| OUT["Human-Ready Output + render_scorecard_svg()"]
    AUDIT -->|"Needs Revision"| POLISH
```

### 2. Multilingual `LocalePack` & Integration Topology

```mermaid
flowchart LR
    CORE["Rust C-ABI Kernel (eloquence_rs)"] --> BRIDGE["ctypes Bridge + Pure-Python Fallback (rust_bridge.py)"]
    LOC["10+ LocalePacks (en, es, fr, de, pt, it, uk, ja, zh, ar + Custom)"] --> BRIDGE
    BRIDGE --> API["Python API (compose, audit, polish, svg)"]
    API --> CLI["CLI (eloquence-engine)"]
    API --> MCP["Stdio JSON-RPC 2.0 MCP Server (eloquence-engine mcp)"]
```

---

## Why `eloquence-engine`?

1. **Zero Runtime Dependencies (`dependencies = []`):** Pure Python stdlib + optional zero-crate Rust `std` `cdylib`. No heavyweight NLP models, no GPU, no external API keys.
2. **Global & Script-Aware:** Single-pass UTF-8 scanner segments Latin, Cyrillic, Arabic, and unspaced CJK (`Chinese` / `Japanese`) characters accurately, detects `script_family`, counts Markdown pipe `tables`, and ignores YAML frontmatter and fenced code blocks.
3. **Line-Numbered Diagnostics & Deterministic Polishing:** Reports exact line numbers for AI filler and bureaucratic jargon, computes a `cognitive_load_index`, checks conclusion framing, strips RLHF throat-clearing via `polish_prose()`, and renders crisp SVG scorecards via `render_scorecard_svg()`.
4. **Classical Public-Domain Foundations:** Grounded in 2,500 years of public-domain rhetorical science (*Inventio, Dispositio, Elocutio, Memoria, Pronuntiatio, Kairos, Imitatio, Vir Bonus*) and psycholinguistic sentence-length variation.

---

## Measured Benchmark (Multilingual Passage, 200 Iterations)

| Backend | Dependencies | Latency / Op | Capabilities |
| :--- | :---: | :---: | :--- |
| **Rust `cdylib` (`ctypes`)** | `0` (`std` only) | **`< 0.1 ms`** | Single-pass UTF-8 + CJK + tables + cadence `stddev` + euphony |
| **Pure Python Fallback** | `0` (stdlib only) | `~0.5 ms` | 1:1 schema & metric parity when `.so` is absent |

---

## Installation

```bash
# 1. Optional: compile the zero-dependency Rust C-ABI accelerator
cargo build --release --manifest-path rust/Cargo.toml

# 2. Install eloquence-engine (Python 3.10+, zero runtime dependencies)
pip install -e .
```

---

## Python API Quickstart

```python
from eloquence_engine import (
    audit_human_presentation,
    compose_human_blueprint,
    polish_prose,
    register_locale_pack,
    render_scorecard_svg,
)

# 1. Compose an audience-calibrated blueprint
blueprint = compose_human_blueprint(
    audience="executive_board",
    intent="persuade_decide",
    usage_domain="executive_business",
    target_surface="executive_brief",
    language="en",
)

# 2. Polish raw AI prose deterministically (preserves code fences)
polished = polish_prose("Certainly! Latency fell from 420 ms to 19 ms. I hope this helps!")

# 3. Audit with Rust C-ABI kernel & render SVG scorecard
report = audit_human_presentation(polished.text, target_surface="executive_brief")
svg_badge = render_scorecard_svg(report)

# 4. Register a custom locale pack at runtime
register_locale_pack("nl", name="Dutch", ai_slop_phrases=("het is belangrijk om op te merken",))
```

---

## Multilingual `LocalePack` Registry

Built-in support for `en` (English), `es` (Spanish), `fr` (French), `de` (German), `pt` (Portuguese), `it` (Italian), `uk` (Ukrainian), `ja` (Japanese), `zh` (Chinese), and `ar` (Arabic), plus runtime extensibility via `register_locale_pack()`.

---

## CLI & MCP Server (`eloquence-engine`)

```bash
eloquence-engine catalog --json
eloquence-engine locales --json
eloquence-engine plan --audience executive_board --intent persuade_decide --target executive_brief
eloquence-engine audit --file README.md --target github_readme --json
eloquence-engine polish --file draft.md
eloquence-engine svg --file draft.md > scorecard.svg
eloquence-engine benchmark --iterations 200 --json
eloquence-engine ste100 --file draft.md --mode procedural --json
eloquence-engine fsm --file draft.md --target rfc_adr_memo --json
eloquence-engine chain --file draft.md --target rfc_adr_memo --json
eloquence-engine mcp   # Stdio JSON-RPC 2.0 MCP server (10 tools)
```

---

## Scope & When NOT to Use

- **Best Fit:** Human-facing emails, messenger updates, executive briefs, RFCs/ADRs, technical documentation, READMEs, web essays, research reports, books, speeches, and slides.
- **Do NOT Use On:** Machine-to-machine wire formats (`JSON-RPC`, `Protobuf`, `SQL DDL`, binary payloads, cryptographic hashes, or raw CLI telemetry).

See [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md) and [docs/SPECIFICATION_AND_LIMITATIONS.md](docs/SPECIFICATION_AND_LIMITATIONS.md) for formal specifications.
