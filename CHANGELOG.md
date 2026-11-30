# Changelog

All notable changes to `eloquence-engine` appear in this file.

## [2.1.0] - 2026-11-29

### Added
- **Context-Gated ASD-STE100 Issue 9 Verifier (`ste100.py`, `composer.py`, `pipeline.py`):** Added `resolve_ste100_policy()` and `audit_ste100()` supporting `strict_procedural` (`<= 20` words) and `ste_flavored_descriptive` (`<= 25` words) modes, `_NON_PARTICIPLES` exclusions, 51 unapproved terms, contractions, noun clusters, and automatic suppression on expressive or non-English prose.

- **Runtime `LocalePack` Audit & Structural Metrics (`auditor.py`):** Wired `get_locale_pack()` into `audit_human_presentation()` and `_collect_line_diagnostics()`, adding `readability_ari`, `passive_voice_hits`, `structural_slop_hits`, and `locale_slop_hits`.

- **Safe Jargon Polisher (`polisher.py`):** Added `replace_jargon: bool = False` to `polish_prose()` to simplify safe wordy phrases outside YAML frontmatter and fenced code blocks.

- **7-Law Rhetorical FSM & 6-Stage Pipeline (`fsm.py`, `pipeline.py`, `mcp_server.py`, `cli.py`):** Added `audit_rhetorical_fsm()`, deterministic `fuzz_rhetorical_transitions()`, `run_eloquence_chain()`, 10 MCP tools, and CLI subcommands `ste100`, `fsm`, `chain`.

## [2.0.0] - 2026-11-29

### Added
- **Universal Clean-Room Core:** Complete language-agnostic, country-neutral, zero-PII architecture with zero external runtime dependencies (`dependencies = []`).

- **Rust C-ABI Kernel (`rust/src/lib.rs`):** Added CJK character/token segmentation (`zh`/`ja`), script-family detection (`latin`, `cyrillic`, `cjk`, `arabic`, `mixed`), pipe-table counting, and universal schema keys (`bureaucratic_jargon_hits`, `euphony_clashes`).

- **Extensible `LocalePack` Registry, Polisher & Scorecard (`locales.py`, `polisher.py`, `svg.py`):** Added 10 built-in locales, `polish_prose()`, line-numbered `diagnostics`, `cognitive_load_index`, and `render_scorecard_svg()`.
