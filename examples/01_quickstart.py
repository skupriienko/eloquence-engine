"""Quickstart example for eloquence-engine v2.3.0."""

from __future__ import annotations

from eloquence_engine import (
    audit_human_presentation,
    compose_human_blueprint,
    polish_prose,
)
from eloquence_engine.rust_core import backend_info


def main() -> None:
    print("Backend:", backend_info())
    blueprint = compose_human_blueprint(
        audience="executive_board",
        intent="persuade_decide",
        usage_domain="executive_business",
        target_surface="executive_brief",
        key_results=["Latency dropped from 420 ms to 19 ms"],
        conclusions=["Approve Thursday rollout"],
    )
    print("Blueprint passed:", blueprint["passed"])

    draft = (
        "Certainly! Let's dive in. Latency dropped from 420 ms to 19 ms "
        "after adding an idempotency key in PostgreSQL. I hope this helps!"
    )
    polished = polish_prose(draft, language="en", replace_jargon=True)
    print("Polished:", polished.text)
    report = audit_human_presentation(polished.text, target_surface="executive_brief")
    print("Audit score:", report["score"], "passed:", report["passed"])


if __name__ == "__main__":
    main()
