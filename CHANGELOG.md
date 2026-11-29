# Changelog

All notable changes to `eloquence-engine` are documented in this file.

## [2.1.0] - 2026-11-29

### Added
- **Runtime `LocalePack` Audit Wiring & Structural Metrics (`auditor.py`):** Wired `get_locale_pack()` into `audit_human_presentation()` and `_collect_line_diagnostics()`, and added `readability_ari`, `passive_voice_hits`, `structural_slop_hits`, and `locale_slop_hits`.
- **Safe Jargon Polisher (`polisher.py`):** Added `replace_jargon: bool = False` to `polish_prose()` to deterministically simplify safe wordy/calque phrases outside YAML frontmatter and fenced code blocks.
- **ASD-STE100 Issue 9 Verifier (`ste100.py`):** Added `audit_ste100()` supporting `procedural` (`<= 20` words) and `descriptive` (`<= 25` words) modes, 50+ unapproved words with replacements, passive voice, contractions, noun clusters, and multi-instruction bullets.
- **7-Law Rhetorical FSM & Fuzzer (`fsm.py`):** Added `audit_rhetorical_fsm()` and deterministic `fuzz_rhetorical_transitions()` with zero-deadlock verification.
- **6-Stage Deterministic Pipeline (`pipeline.py`):** Added `run_eloquence_chain()` with wire-boundary gating and SHA-256 receipt generation.
- **10 MCP Tools & CLI Subcommands (`mcp_server.py`, `cli.py`):** Added `eloquence_ste100`, `eloquence_fsm`, `eloquence_chain`, `eloquence_svg`, protocol negotiation, `ping`, `isError`, JSON-RPC `-32601`, and CLI `ste100` / `fsm` / `chain`.

## [2.0.0] - 2026-11-29

### Added
- **Universal Clean-Room Core:** Complete language-agnostic, country-neutral, zero-PII architecture with zero external runtime dependencies (`dependencies = []`).
- **Rust C-ABI Kernel v2.0.0 (`rust/src/lib.rs`):** Added CJK character/token segmentation (`zh`/`ja`), script-family detection (`latin`, `cyrillic`, `cjk`, `arabic`, `mixed`), Markdown pipe-table counting, word-boundary-safe multilingual markers, and universal schema keys (`bureaucratic_jargon_hits`, `euphony_clashes`).
- **Extensible `LocalePack` Registry (`locales.py`):** Built-in packs for `en`, `es`, `fr`, `de`, `pt`, `it`, `uk`, `ja`, `zh`, `ar` plus `register_locale_pack()`.
- **Deterministic Polisher & Visual Scorecard (`polisher.py`, `svg.py`):** Added `polish_prose()`, line-numbered `diagnostics`, `cognitive_load_index`, `conclusion_framing_ok`, and `render_scorecard_svg()`.
- **16 Canonical Target Surfaces & 6 MCP Tools:** Added `legal_forensic_brief` and expanded CLI (`polish`, `svg`, `locales`) and MCP (`eloquence_polish`, `eloquence_locales`).
