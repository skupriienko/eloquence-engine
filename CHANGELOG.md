# Changelog

All notable changes to `eloquence-engine` appear in this file.

## [2.5.2] - 2026-12-22

- Resolve rust/Cargo.toml version lag (2.4.0 -> 2.5.2) and synchronize pyproject.toml, rust/Cargo.toml, and package __version__ for v2.5.2.

## [2.5.0] - 2026-12-15

### Added
- **ISO 24495-1:2023 Plain-Language Check (`auditor.py`):** Added `audit_iso24495_plain_language()` evaluating sentence length, headings, and conditional markers.
- **Narrative-Conflict Hints (`auditor.py`):** Added `detect_narrative_conflict_hints()` for causal/conflict turning-point signals.
- **Docs Parity (`README.md`):** Aligned 17+1 surfaces and 11 MCP tools documentation.

## [2.4.0] - 2026-12-12

### Added & Fixed
- **Section-Headed Modular Encyclopedic Blocks (`rules.py`, `fsm.py`):** Updated `URR-061` (`encyclopedic_missing_definition_lead`) and `LAW_01_REACHABLE_OPENING` to strip standalone `==...==` / `#...` heading lines and evaluate the opening 2-paragraph lead window on section-headed encyclopedic blocks (where paragraph 1 may present constitutional/historical chronology and paragraph 2 provides the `—` definitional clause), while continuing to reject rhetorical-question openings and keeping full headword articles passing.
- **Bridge Alias (`__init__.py`):** Exported `audit_eloquence` as an alias for `audit_human_presentation`.

## [2.3.3] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [2.3.2] - 2026-12-08

### Added & Fixed
- **Concise Technical Specification (`docs/spec.md`):** Added `docs/spec.md` aligned with the 17-surface taxonomy, 62 universal rhetorical rules, pure-safe-Rust worker, and 11-tool MCP server.
- **Worker & MCP Hardening (`rust_core/worker.py`, `mcp_server.py`, `svg.py`):** Hardened Rust worker subprocess handling, MCP error responses, and SVG scorecard output with expanded unit tests.
- **Documentation & Metadata:** Updated `README.md` with `v2.3.2` badge, `## Technical Architecture & Specialist Reference`, `## When NOT to Use`, `## Maintainer`, and pain-first `pyproject.toml` description.

## [2.3.0] - 2026-12-01

### Added
- **Encyclopedic Article Target Surface (`taxonomy.py`, `composer.py`, `ste100.py`, `rules.py`, `fsm.py`):** Added `encyclopedic_article` as the 17th target surface (`max_words=2500`, `min_sigma=2.0`, `Genus-Differentia definition lead -> chronological/thematic synthesis -> verified bibliography`), routed to specialist profile `encyclopedic_entry`, disabled `ASD-STE100` restriction on reference entries, and added `URR-061` (`Genus-Differentia Encyclopedic Lead`) and `URR-062` (`Third-Person Encyclopedic Neutrality`) with deterministic `encyclopedic_neutrality_violation` and `encyclopedic_missing_definition_lead` detectors.

## [2.2.0] - 2026-11-30

### Added
- **Universal Rhetorical Rules & Structural Detectors (`rules.py`):** Added 60 clean-room `UNIVERSAL_RHETORICAL_RULES` across 12 rhetorical and editorial families, `select_applicable_rules()`, `audit_rhetorical_rules()` (detecting rule-of-three padding, bold-bullet monotony, vague weasel attribution, nominalized genitive chains, unproven superlatives, accusatory why-questions, topic-only slide titles, and sycophantic wrap-up closers), and `verify_semantic_preservation()` (verifying zero loss of numbers, inline code spans, URLs, and negation polarity).

- **Voice Protect-List (`auditor.py`, `polisher.py`):** Added `protect_terms` parameter to `audit_human_presentation()` and `polish_prose()` so intentional domain terms are never flagged or stripped as filler.

- **Pipeline, CLI & MCP (`pipeline.py`, `cli.py`, `mcp_server.py`):** Wired `rule_audit` and `preservation` into `run_eloquence_chain()`, added `eloquence-engine rules`, and exposed `eloquence_rules` as the 11th MCP tool.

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
