# Changelog

All notable changes to `eloquence-engine` are documented in this file.

## [2.0.0] - 2026-11-29

### Added
- **Universal Clean-Room Core:** Complete language-agnostic, country-neutral, zero-PII architecture with zero external runtime dependencies (`dependencies = []`).
- **Rust C-ABI Kernel v2.0.0 (`rust/src/lib.rs`):** Added CJK character/token segmentation (`zh`/`ja`), script-family detection (`latin`, `cyrillic`, `cjk`, `arabic`, `mixed`), Markdown pipe-table counting, word-boundary-safe multilingual markers, and universal schema keys (`bureaucratic_jargon_hits`, `euphony_clashes`).
- **Extensible `LocalePack` Registry (`locales.py`):** Built-in packs for `en`, `es`, `fr`, `de`, `pt`, `it`, `uk`, `ja`, `zh`, `ar` plus `register_locale_pack()`.
- **Deterministic Polisher & Visual Scorecard (`polisher.py`, `svg.py`):** Added `polish_prose()`, line-numbered `diagnostics`, `cognitive_load_index`, `conclusion_framing_ok`, and `render_scorecard_svg()`.
- **16 Canonical Target Surfaces & 6 MCP Tools:** Added `legal_forensic_brief` and expanded CLI (`polish`, `svg`, `locales`) and MCP (`eloquence_polish`, `eloquence_locales`).
