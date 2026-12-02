"""Edge cases (CJK, machine-wire bypass) and Rust-vs-Python benchmark."""

from __future__ import annotations

from eloquence_engine import audit_human_presentation, audit_rhetorical_fsm
from eloquence_engine.rust_core import analyze_prose_fast, benchmark_backends


def main() -> None:
    cjk = "データベースの障害が復旧しました。遅延は420ミリ秒から19ミリ秒に低下しました。"
    metrics = analyze_prose_fast(cjk)
    print("CJK script_family:", metrics["script_family"], "words:", metrics["words"])

    wire = audit_rhetorical_fsm('{"jsonrpc":"2.0","id":1}', is_machine_wire=True)
    print("Wire bypass passed:", wire["passed"])

    audit = audit_human_presentation("", target_surface="email")
    print("Empty audit score:", audit["score"])

    bench = benchmark_backends(iterations=20)
    print("Benchmark:", bench)


if __name__ == "__main__":
    main()
