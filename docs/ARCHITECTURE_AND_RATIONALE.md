# Architecture and Design Rationale (`eloquence-engine v2.0.0`)

## Dual-Layer Separation

`eloquence-engine` separates deterministic, high-throughput structural analysis from higher-level editorial orchestration:

1. **Rust C-ABI Kernel (`rust/src/lib.rs`):** Zero-crate `std`-only `cdylib` (`eloquence_analyze_utf8` / `eloquence_free_buf`) performing a single $O(N)$ UTF-8 scalar pass over prose after stripping YAML frontmatter and fenced code blocks.
2. **Python Control Plane (`src/eloquence_engine/`):** Pure-stdlib `ctypes` bridge with 1:1 Python fallback (`rust_bridge.py`), extensible `LocalePack` registry (`locales.py`), 7-axis planner (`composer.py`), deterministic polisher (`polisher.py`), line-diagnostic auditor (`auditor.py`), SVG scorecard renderer (`svg.py`), CLI (`cli.py`), and JSON-RPC 2.0 stdio MCP server (`mcp_server.py`).

## Security & Robustness Invariants

- **Zero ReDoS (`CWE-1333`):** The Rust scanner uses linear byte-slice search with Unicode boundary checks rather than backtracking regex engines.
- **Zero External Runtime Dependencies:** Eliminates supply-chain risk and allows instant embedding in air-gapped CI/CD, containers, and local IDE MCP servers.
