# Architecture and Design Rationale (`eloquence-engine v2.2.0`)

**Decision (BLUF):** Separate single-pass UTF-8 lexical telemetry (`rust/src/lib.rs`, `std`-only `cdylib`) from 7-axis editorial orchestration, policy-gated `ASD-STE100` verification, and finite-state discourse checking (`src/eloquence_engine/`) with zero external Python runtime dependencies (`dependencies = []`).

Benchmark evidence confirms `< 90 us` Rust execution (`~0.5 ms` Python fallback) with zero CVEs.

---

## System Topology

```mermaid
flowchart LR
    subgraph RUST["Data Plane: rust/src/lib.rs (cdylib)"]
        STRIP["Frontmatter + Fence Stripper"] --> SCAN["O(N) UTF-8 + CJK Scalar Pass"]
        SCAN --> METRICS["25 ProseMetrics JSON"]
    end

    subgraph PY["Control Plane: src/eloquence_engine/ (0 Deps)"]
        BRIDGE["rust_bridge.py (ctypes + 1:1 Python Fallback)"]
        TAX["taxonomy.py (7 Axes, 16 Surfaces)"]
        LOC["locales.py (10+ LocalePacks)"]
        COMP["composer.py"]
        POL["polisher.py (protect_terms)"]
        STE["ste100.py (Context Gate)"]
        RULES["rules.py (60 Rules + Preservation)"]
        AUD["auditor.py (protect_terms)"]
        FSM["fsm.py (7 Laws + Fuzzer)"]
        PIPE["pipeline.py (6 Stages + SHA-256)"]
        IO["cli.py + mcp_server.py + svg.py"]
    end

    METRICS --> BRIDGE --> AUD --> PIPE --> IO
    TAX --> COMP --> PIPE
    LOC --> POL --> PIPE
    STE --> PIPE
    FSM --> PIPE
```

---

## 5-Layer Engineering Rationale (General to Specific)

### Layer 1: CS / OS / Protocol Fundamentals
Single-pass $O(N)$ finite-state scanning over contiguous UTF-8 byte buffers (`*const u8, len: usize` across C-ABI) guarantees linear runtime without regex backtracking. A deterministic Mealy state machine (`fsm.py`) verifies rhetorical transitions (`HOOK_BLUF -> CONTEXT -> EVIDENCE -> MECHANISM -> COUNTER_RISK -> TAKEAWAY_DECISION`), while `mcp_server.py` speaks newline-delimited JSON-RPC 2.0 over `stdin`/`stdout`.

### Layer 2: Threat Model & Failure Modes
1. **ReDoS (`CWE-1333`):** Unbounded backtracking on adversarial Markdown inputs stalls CI or IDE agent loops; linear slicing in Rust and bounded regexes in Python prevent stalls.
2. **Context-Blind Linting:** Applying strict 20-word `ASD-STE100` limits to speeches, stories, or Ukrainian prose destroys rhetorical cadence (`sigma`) and emits false positives.
3. **Silent `LocalePack` Bypass:** Custom runtime packs registered via `register_locale_pack()` fail silently unless `auditor.py` checks `get_locale_pack(eff_lang)`.
4. **Machine-Wire Corruption:** Rewriting `JSON-RPC`, `Protobuf`, or `SQL DDL` breaks downstream parsers; `pipeline.py` and `fsm.py` enforce a hard wire-boundary gate (`LAW_07`).

### Layer 3: Engineering Trade-off & Design Choice (SemVer)
We reject heavyweight ML tokenizers and third-party dependency trees in favor of `dependencies = []` plus an optional `std`-only Rust `cdylib`. This trades deep syntactic parsing for sub-millisecond cold start (`< 90 µs` Rust, `~0.5 ms` Python) and zero supply-chain surface. All `v2.1.0` additions (`ste100.py`, `fsm.py`, `pipeline.py`, `resolve_ste100_policy`) remain 100% backward-compatible with `v2.0.0` callers.

### Layer 4: Language Runtime & Stdlib Implementation
Rust allocates the output JSON buffer via `Box::into_raw` (`eloquence_analyze_utf8`) and reclaims it via `Box::from_raw` (`eloquence_free_buf`). Python invokes both symbols through `ctypes.CDLL` inside `try/finally` blocks to guarantee zero heap leaks. Core Python structures use `@dataclass(frozen=True, slots=True)`, `hashlib.sha256`, `html.escape`, and `random.Random(seed)` for reproducible fuzzing.

### Layer 5: SDK, CLI, MCP & Multilingual Edge Cases
The scanner strips YAML frontmatter (`---`) and fenced code blocks before computing word counts, `readability_ari`, `passive_voice_hits`, and `structural_slop_hits`. It segments unspaced CJK (`U+4E00..U+9FFF`, `U+3040..U+30FF`), detects Cyrillic phonotactic clashes (`у/в`, `і/й`), excludes non-participle `-ed` words (`speed`, `need`, `seed`, `red`) in `ste100.py`, and negotiates MCP protocol versions `2024-11-05` through `2025-11-25`.

---

## Next Decision & Consequences

- **Positive:** Sub-millisecond CI/MCP execution, deterministic regression receipts, zero external CVEs, and strict separation between technical specs and expressive prose.
- **Accepted Limit:** Lexical heuristics measure structure and surface clarity rather than empirical truth; pair with domain fact-checking for verifiable claims.
- **Decision:** Keep the core package dependency-free and adopt `run_eloquence_chain()` as the default CI gate for human-facing documentation.

## When NOT to Use

Do **not** route machine wire formats (`JSON-RPC`, `Protobuf`, `SQL DDL`, binary frames, cryptographic hashes) or poetic verse through `eloquence-engine`. **Next step:** Deploy `run_eloquence_chain()` as the default CI gate for human-facing technical documentation.
