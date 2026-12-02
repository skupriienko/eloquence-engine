# Specification and Fundamental Limitations (`eloquence-engine v2.3.0`)

**Scope:** Normative specification for the 7-axis taxonomy, 25 prose metrics, 62 universal rhetorical rules across 12 families, `protect_terms` and semantic preservation invariants, context-gated `ASD-STE100` Issue 9 verifier, 7-Law Rhetorical FSM, 6-stage pipeline, and 11-tool JSON-RPC 2.0 MCP server.

---

## 1. 7-Axis Taxonomy & 17 Canonical Target Surfaces

`compose_human_blueprint()` resolves **8 usage domains**, **8 audience archetypes**, **8 intents**, **17 target surfaces**, **4 interpersonal modes**, **4 task modes**, and **8 classical/meta rhetorical canons**:

### Technical Surfaces (`ASD-STE100` Enabled in English)

| Surface Slug | Mode | Max Words | Min `sigma` | Default STE-100 Policy |
| :--- | :--- | :---: | :---: | :--- |
| `docs_runbook` | `written` | 1500 | 1.8 | `strict_procedural` |
| `rfc_adr_memo` | `written` | 1800 | 2.5 | `ste_flavored_descriptive` |
| `github_readme` | `written` | 1200 | 1.5 | `ste_flavored_descriptive` |
| `research` | `written` | 5000 | 3.0 | `ste_flavored_descriptive` |
| `ai_chat_response` | `written` | 900 | 1.8 | `ste_flavored_descriptive` |

### Expressive & Interpersonal Surfaces (`ASD-STE100` Disabled)

| Surface Slug | Mode | Max Words | Min `sigma` | STE-100 |
| :--- | :--- | :---: | :---: | :--- |
| `email` | `written` | 260 | 1.8 | `disabled` |
| `slack_messengers` | `written` | 140 | 1.5 | `disabled` |
| `social_media_post` | `written` | 220 | 2.5 | `disabled` |
| `article` | `written` | 2500 | 3.0 | `disabled` |
| `book` | `written` | 8000 | 3.5 | `disabled` |
| `speech` | `spoken` | 2400 | 3.0 | `disabled` |
| `presentation` | `visual_spoken` | 600 | 2.2 | `disabled` |
| `website` | `written` | 1600 | 2.5 | `disabled` |
| `personal_note` | `written` | 220 | 2.0 | `disabled` |
| `executive_brief` | `written` | 450 | 2.2 | `disabled` |
| `legal_forensic_brief` | `written` | 3000 | 2.8 | `disabled` |

---

## 2. Prose Metrics & Audit Scoring (`auditor.py`)

`audit_human_presentation()` passes prose through `analyze_prose_fast()` (pure-safe-Rust `eloquence-rs --worker` or 1:1 Python fallback) and computes 25 core metrics plus `locale_slop_hits`, `readability_ari`, `passive_voice_hits`, `structural_slop_hits`, and `cognitive_load_index`.

1. Start at `score = 100.0`.
2. Subtract `min(40, ai_slop_hits * 12)` (`high`), `min(30, bureaucratic_jargon_hits * 10)` (`high`), `min(15, euphony_clashes * 5)` (`medium`), `10` for low cadence burstiness when `sentences >= 5` (`medium`), `min(12, long_paragraphs * 6)` for paragraphs `> 95` words (`medium`), `min(12, structural_slop_hits * 6)` (`medium`), `8` for skipped headings or surface length overflow (`> 1.5 * max_words`), and `min(10, passive_voice_hits * 3)` when `passive_voice_hits > 3`.
3. Pass condition: zero `critical`/`high` blocking issues AND `score >= 75.0`.

---

## 3. Context-Gated `ASD-STE100` Issue 9 (`ste100.py`)

`resolve_ste100_policy()` activates STE-100 only on English technical/operational contexts:

1. **Non-English Guard:** Any language other than `en`/`auto` returns `applicable=False, mode="disabled"`.
2. **Expressive Guard:** Narrative, oratorical, social, executive, or personal contexts return `applicable=False, mode="disabled"`.
3. **Strict Procedural (`<= 20` words/sentence):** Enforces 1 instruction per bullet, active voice, zero contractions, `<= 3`-word noun clusters, and 51 controlled vocabulary replacements.
4. **STE-Flavored Descriptive (`<= 25` words/sentence):** Enforces clarity rules while preserving epistemic hedges (`can`, `may`, `might`).

---

## 4. 7-Law Rhetorical FSM & 6-Stage Pipeline (`fsm.py`, `pipeline.py`)

`audit_rhetorical_fsm()` classifies segments into `(HOOK_BLUF, CONTEXT, EVIDENCE, MECHANISM, COUNTER_RISK, TAKEAWAY_DECISION)` and checks `LAW_01_REACHABLE_OPENING` through `LAW_07_WIRE_BOUNDARY_GUARD`. `fuzz_rhetorical_transitions(trials=64, seed=42)` verifies zero deadlocks and deterministic rejection of invalid state jumps.

`run_eloquence_chain()` executes stages `wire_boundary_gate -> compose_blueprint -> deterministic_polish -> [ste100_check] -> rust_c_abi_audit -> rhetorical_fsm_and_receipt` and emits a canonical `sha256` receipt.

---

## 5. 10-Tool JSON-RPC 2.0 MCP Server (`mcp_server.py`)

Supports `initialize` (`2024-11-05`..`2025-11-25`), `ping`, `tools/list`, `tools/call`, and `notifications/*`, returning `-32601` for unknown methods and `isError: true` on invalid tool parameters. Tools: `eloquence_plan`, `eloquence_audit`, `eloquence_polish`, `eloquence_ste100`, `eloquence_fsm`, `eloquence_chain`, `eloquence_svg`, `eloquence_locales`, `eloquence_catalog`, `eloquence_benchmark`.

---

## 6. Fundamental Limitations (`When NOT to Use`)

1. **Machine Wire Protocols:** Never rewrite `JSON-RPC`, `Protobuf`, `SQL DDL`, binary frames, or cryptographic digests.
2. **Semantic Fact-Checking:** Metrics quantify rhetorical ergonomics, not factual accuracy; pair with domain verification.
3. **Poetic / Verse Meter:** Deliberate repetition or meter in poetry can trigger `euphony_clashes` or cadence alerts.
4. **English-Only STE-100:** `ASD-STE100` vocabulary and passive-voice rules apply strictly to English technical documentation.
