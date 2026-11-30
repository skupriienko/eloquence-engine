"""Quickstart example for `eloquence-engine v2.1.0`."""

from eloquence_engine import (
    audit_ste100,
    compose_human_blueprint,
    polish_prose,
    render_scorecard_svg,
    run_eloquence_chain,
)


def run_demo() -> None:
    blueprint = compose_human_blueprint(
        audience="executive_board",
        intent="persuade_decide",
        usage_domain="engineering_it",
        target_surface="rfc_adr_memo",
        language="en",
    )
    print("Recommended canon:", blueprint["recommended_canon"])
    print("Context-gated STE-100:", blueprint["ste100_policy"]["tier"])

    raw = (
        "Certainly! We must utilize an idempotency key in order to stop duplicate webhooks.\n\n"
        "Because PostgreSQL rejects duplicates at commit time, retries stay safe.\n\n"
        "Evidence: Latency dropped from 420 ms to 19 ms across 12,000 requests.\n\n"
        "However, if table bloat grows, lock contention remains a trade-off.\n\n"
        "Next step: deploy Thursday at 10:00 UTC.\n\n"
        "I hope this helps!"
    )
    polished = polish_prose(raw, replace_jargon=True)
    chain = run_eloquence_chain(polished.text, target_surface="rfc_adr_memo", intent="persuade_decide")
    print("Chain passed:", chain["passed"], "Score:", chain["audit"]["score"], "Receipt:", chain["receipt_sha256"][:12])
    print("SVG bytes:", len(render_scorecard_svg(chain["audit"])))

    skipped = audit_ste100(
        "We don't utilize short sentences on stage.",
        mode="auto",
        target_surface="speech",
        usage_domain="public_media",
        intent="inspire_storytell",
        enforce_context_gate=True,
    )
    print("Speech STE-100 skipped:", skipped["skipped"])


if __name__ == "__main__":
    run_demo()
