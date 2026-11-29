"""Minimal quickstart example for `eloquence-engine v2.0.0`."""

from eloquence_engine import (
    audit_human_presentation,
    compose_human_blueprint,
    polish_prose,
    render_scorecard_svg,
)


def run_demo() -> None:
    blueprint = compose_human_blueprint(
        audience="executive_board",
        intent="persuade_decide",
        target_surface="executive_brief",
        language="en",
    )
    print("Recommended canon:", blueprint["recommended_canon"])

    raw = "Certainly! Latency dropped from 420 ms to 19 ms after adding idempotency. I hope this helps!"
    polished = polish_prose(raw)
    report = audit_human_presentation(polished.text, target_surface="executive_brief")
    print("Score:", report["score"], "Backend:", report["metrics"]["backend"])
    print("SVG bytes:", len(render_scorecard_svg(report)))


if __name__ == "__main__":
    run_demo()
