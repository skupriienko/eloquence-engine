# Technical Specification (`eloquence-engine v2.3.2`)

**Scope:** Normative specification for the 7-axis rhetorical taxonomy (17 target surfaces), 25+ prose metrics, 62 universal rhetorical rules (`URR-001`–`URR-062`), `protect_terms` semantic preservation, context-gated `ASD-STE100` Issue 9 verifier, 7-Law Rhetorical FSM, 6-stage deterministic pipeline, and 11-tool JSON-RPC 2.0 MCP server.

---

## 1. 7-Axis Taxonomy & 17 Target Surfaces (`taxonomy.py`, `composer.py`)

`compose_human_blueprint()` resolves **8 usage domains**, **8 audience archetypes**, **8 intents**, **17 target surfaces**, **4 interpersonal modes**, **4 task modes**, and **8 rhetorical canons**.

| Category | Surface Slugs | Default `ASD-STE100` Policy |
| :--- | :--- | :--- |
| **Strict Procedural** | `docs_runbook` | `strict_procedural` (`<= 20` words/sentence) |
| **STE-Flavored Descriptive** | `rfc_adr_memo`, `github_readme`, `research`, `ai_chat_response` | `ste_flavored_descriptive` (`<= 25` words/sentence) |
| **Expressive / Reference** | `email`, `slack_messengers`, `social_media_post`, `article`, `book`, `speech`, `presentation`, `website`, `personal_note`, `executive_brief`, `legal_forensic_brief`, `encyclopedic_article` | `disabled` |

---

## 2. Pure-Safe-Rust Scanner & Audit Scoring (`rust/src/lib.rs`, `auditor.py`)

`analyze_prose_fast()` dispatches to `eloquence-rs --worker` (compiled with `#![forbid(unsafe_code)]`) or a 1:1 Python fallback (`rust_bridge.py`). It computes 25 core metrics (including UTF-8 + CJK segmentation, script-family detection, sentence burstiness `sigma`, pipe-table counts, and euphony clashes) plus `locale_slop_hits`, `readability_ari`, `passive_voice_hits`, `structural_slop_hits`, and `cognitive_load_index`.

1. Start at `score = 100.0`.
2. Deduct penalties for `ai_slop_hits` (`high`), `bureaucratic_jargon_hits` (`high`), `euphony_clashes` (`medium`), low cadence burstiness when `sentences >= 5` (`medium`), long paragraphs `> 95` words (`medium`), `structural_slop_hits` (`medium`), heading skips or length overflow `> 1.5 * max_words`, and `passive_voice_hits > 3`.
3. Pass condition: zero `critical`/`high` blocking issues AND `score >= 75.0`.
4. `protect_terms` exempts intentional domain vocabulary from filler/jargon penalties.

---

## 3. Universal Rhetorical Rules & Semantic Preservation (`rules.py`)

`UNIVERSAL_RHETORICAL_RULES` defines 62 clean-room rules across 12 rhetorical and editorial families (including `URR-061` Genus-Differentia Encyclopedic Lead and `URR-062` Third-Person Encyclopedic Neutrality). `audit_rhetorical_rules()` detects rule-of-three padding, bold-bullet monotony, vague weasel attribution, nominalized genitive chains, unproven superlatives, accusatory why-questions, topic-only slide titles, sycophantic wrap-up closers, and encyclopedic neutrality/lead issues. `verify_semantic_preservation()` guarantees zero loss of numbers, inline code spans, URLs, and negation polarity after polishing.

---

## 4. Context-Gated `ASD-STE100` Issue 9 (`ste100.py`)

`resolve_ste100_policy()` activates STE-100 only on English technical/operational contexts (`en`/`auto`). Non-English prose and expressive surfaces (`speech`, `article`, `book`, `encyclopedic_article`, etc.) return `applicable=False, mode="disabled"`.

---

## 5. 7-Law Rhetorical FSM & 6-Stage Pipeline (`fsm.py`, `pipeline.py`)

`audit_rhetorical_fsm()` classifies prose segments into `(HOOK_BLUF, CONTEXT, EVIDENCE, MECHANISM, COUNTER_RISK, TAKEAWAY_DECISION)` and verifies `LAW_01_REACHABLE_OPENING` through `LAW_07_WIRE_BOUNDARY_GUARD`. `run_eloquence_chain()` runs `wire_boundary_gate -> compose_blueprint -> deterministic_polish -> [ste100_check] -> rust_c_abi_audit -> rhetorical_fsm_and_receipt` and emits a canonical `sha256` receipt.

---

## 6. 11-Tool JSON-RPC 2.0 MCP Server & CLI (`mcp_server.py`, `cli.py`)

Stdio JSON-RPC 2.0 MCP server (`eloquence-engine mcp`) exposes 11 tools: `eloquence_plan`, `eloquence_audit`, `eloquence_polish`, `eloquence_ste100`, `eloquence_fsm`, `eloquence_chain`, `eloquence_svg`, `eloquence_locales`, `eloquence_catalog`, `eloquence_benchmark`, and `eloquence_rules`.

---

## 7. Fundamental Limitations

- Never run on machine wire formats (`JSON-RPC`, `Protobuf`, `SQL DDL`, binary frames, or hashes).
- Metrics evaluate rhetorical structure and prose ergonomics, not factual truth.
- Deliberate poetic meter or repetition can trigger cadence or euphony alerts.
- `ASD-STE100` rules apply strictly to English technical documentation.
