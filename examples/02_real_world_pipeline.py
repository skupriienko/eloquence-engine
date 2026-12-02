"""Real-world 6-stage pipeline and ASD-STE100 context-gating example."""

from __future__ import annotations

from eloquence_engine import run_eloquence_chain


def main() -> None:
    memo = (
        "## Incident Decision\n\n"
        "In order to prevent duplicate charges, we moved webhook dispatch into the same "
        "database transaction. Duplicate events fell from 140/day to 0/day.\n\n"
        "Deploy the migration before Friday 12:00 UTC."
    )
    result = run_eloquence_chain(
        memo,
        audience="peer_colleague",
        intent="persuade_decide",
        usage_domain="engineering_it",
        target_surface="rfc_adr_memo",
        language="en",
    )
    print("Chain passed:", result["passed"])
    print("Final score:", result["audit"]["score"])
    print("Receipt SHA-256:", result["receipt_sha256"][:16])


if __name__ == "__main__":
    main()
