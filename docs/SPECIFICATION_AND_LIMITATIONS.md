# Specification and Fundamental Limitations (`eloquence-engine v2.0.0`)

## Intended Scope

`eloquence-engine` evaluates and prepares **human-facing prose** across 16 target surfaces (`email`, `slack_messengers`, `social_media_post`, `article`, `book`, `research`, `ai_chat_response`, `speech`, `presentation`, `website`, `github_readme`, `rfc_adr_memo`, `docs_runbook`, `personal_note`, `executive_brief`, `legal_forensic_brief`).

## Explicit Limitations (When NOT to Use)

1. **Machine Wire Protocols:** Do not pass `JSON-RPC`, `Protobuf`, `SQL DDL`, binary frames, or cryptographic hashes through prose rewriting.
2. **Semantic Fact-Checking:** Sentence cadence, cognitive load, and anti-slop heuristics measure rhetorical ergonomics, not factual truth. Pair with domain verification for empirical claims.
3. **Poetic / Verse Meter:** Intentional repetition in poetry or song lyrics can trigger `euphony_clashes` or burstiness warnings.
