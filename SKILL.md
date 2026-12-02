---
name: eloquence-engine
description: Universal human-presentation, classical rhetoric, cadence, euphony, context-gated ASD-STE100, and 7-Law FSM engine (Python + Pure-Safe-Rust) for human-facing AI output.
tags: [eloquence, rhetoric, human-presentation, writing, anti-slop, ste100, rust, mcp]
version: "2.3.0"
---

# Eloquence Engine (`v2.3.0`)

Use `eloquence_engine` (Python API, CLI, or 11-tool stdio MCP server) whenever an AI workflow produces text intended **for human readers** across 8 usage domains, 8 audience archetypes, 8 intents, 17 target surfaces (including `encyclopedic_article`), 62 universal rhetorical rules, and 10+ languages.

```mermaid
flowchart LR
    A["1. Wire Gate"] --> B["2. Plan (ste100_policy)"]
    B --> C["3. Polish (replace_jargon)"]
    C --> D["4. Context-Gated STE-100"]
    D --> E["5. Pure-Safe-Rust Audit + 7-Law FSM"]
```

## Quick Commands

- **Plan:** `eloquence-engine plan --audience peer_colleague --intent inform_explain --target github_readme`
- **Polish:** `eloquence-engine polish --file draft.md --replace-jargon`
- **Audit:** `eloquence-engine audit --file draft.md --target email --json`
- **Context-Gated STE-100:** `eloquence-engine ste100 --file runbook.md --target docs_runbook --enforce-context-gate --json`
- **6-Stage Chain:** `eloquence-engine chain --file memo.md --target rfc_adr_memo --json`
- **Rules & Preservation:** `eloquence-engine rules --surface rfc_adr_memo --file draft.md --preserve-against orig.md --json`
- **MCP (`11` tools):** `eloquence-engine mcp` (`eloquence_plan`, `eloquence_audit`, `eloquence_polish`, `eloquence_ste100`, `eloquence_fsm`, `eloquence_chain`, `eloquence_rules`, `eloquence_svg`, `eloquence_locales`, `eloquence_catalog`, `eloquence_benchmark`)
