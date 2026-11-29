---
name: eloquence-engine
description: Universal human-presentation, classical rhetoric, cadence, euphony, and anti-slop engine (Python + Rust C-ABI) for any human-facing AI output.
tags: [eloquence, rhetoric, human-presentation, writing, anti-slop, rust, mcp]
version: "2.1.0"
---

# Eloquence Engine (`v2.1.0`)

Use `eloquence_engine` (Python API, CLI, or stdio MCP server) whenever an AI workflow produces text intended **for human readers** across 8 usage domains, 8 audience archetypes, 8 intents, 16 target surfaces, and 10+ languages.

```mermaid
flowchart LR
    A["1. Check Boundary (Human vs Machine Wire)"] --> B["2. Plan (compose_human_blueprint)"]
    B --> C["3. Polish (polish_prose)"]
    C --> D["4. Audit (audit_human_presentation via Rust C-ABI)"]
```

## Quick Usage

- **Plan:** `eloquence-engine plan --audience peer_colleague --intent inform_explain --target github_readme`
- **Polish:** `eloquence-engine polish --file draft.md`
- **Audit:** `eloquence-engine audit --file draft.md --target email --json`
- **MCP:** `eloquence-engine mcp` (`eloquence_plan`, `eloquence_audit`, `eloquence_polish`, `eloquence_ste100`, `eloquence_fsm`, `eloquence_chain`, `eloquence_svg`, `eloquence_locales`, `eloquence_catalog`, `eloquence_benchmark`)
