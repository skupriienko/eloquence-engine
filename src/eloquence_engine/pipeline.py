"""6-Stage Deterministic Tool-Chaining Pipeline (`eloquence-engine v2.1.0`)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from .auditor import audit_human_presentation
from .composer import compose_human_blueprint
from .fsm import audit_rhetorical_fsm, is_machine_wire_payload
from .locales import detect_language
from .polisher import polish_prose
from .rules import audit_rhetorical_rules, verify_semantic_preservation
from .ste100 import audit_ste100, resolve_ste100_policy
from .svg import render_scorecard_svg


def _compute_receipt_sha256(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def run_eloquence_chain(
    text: str,
    *,
    audience: str = "peer_colleague",
    intent: str = "inform_explain",
    usage_domain: str = "engineering_it",
    target_surface: str = "ai_chat_response",
    language: str = "auto",
    enable_ste100: bool | None = None,
) -> dict[str, Any]:
    """Execute the 6-stage deterministic eloquence pipeline with wire-boundary gating and SHA-256 receipt."""
    raw = text or ""
    stages_executed: list[str] = ["wire_boundary_gate"]

    if is_machine_wire_payload(raw):
        receipt_body = {
            "bypassed": True,
            "stages_executed": stages_executed,
            "target_surface": target_surface,
            "input_sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
        }
        return {
            "bypassed": True,
            "passed": True,
            "reason": "Machine wire payload detected; rhetorical rewriting bypassed.",
            "stages_executed": stages_executed,
            "polished_text": raw,
            "blueprint": None,
            "ste100": None,
            "audit": None,
            "fsm": None,
            "svg": "",
            "receipt_sha256": _compute_receipt_sha256(receipt_body),
        }

    eff_lang = detect_language(raw, hint=language)
    stages_executed.append("compose_blueprint")
    blueprint = compose_human_blueprint(
        audience=audience,
        intent=intent,
        usage_domain=usage_domain,
        target_surface=target_surface,
        language=eff_lang,
    )

    stages_executed.append("deterministic_polish")
    polished = polish_prose(raw, language=eff_lang, replace_jargon=True)

    ste_policy = resolve_ste100_policy(
        target_surface=target_surface,
        usage_domain=usage_domain,
        audience=audience,
        intent=intent,
        language=eff_lang,
    )
    run_ste = (
        bool(enable_ste100)
        if enable_ste100 is not None
        else (bool(ste_policy["applicable"]) and target_surface in {"rfc_adr_memo", "docs_runbook"})
    )
    ste100_report: dict[str, Any] | None = None
    if run_ste:
        stages_executed.append("ste100_check")
        ste100_report = audit_ste100(
            polished.text,
            mode="auto",
            target_surface=target_surface,
            usage_domain=usage_domain,
            audience=audience,
            intent=intent,
            language=eff_lang,
            enforce_context_gate=True,
        )

    stages_executed.append("rust_c_abi_audit")
    audit_report = audit_human_presentation(
        polished.text,
        target_surface=target_surface,
        audience=audience,
        intent=intent,
        language=eff_lang,
    )

    stages_executed.append("rhetorical_fsm_and_receipt")
    fsm_report = audit_rhetorical_fsm(polished.text, target_surface=target_surface)
    rule_audit = audit_rhetorical_rules(
        polished.text,
        target_surface=target_surface,
        intent=intent,
        language=eff_lang,
    )
    preservation = verify_semantic_preservation(raw, polished.text)
    svg = render_scorecard_svg(audit_report)

    receipt_body = {
        "bypassed": False,
        "stages_executed": stages_executed,
        "target_surface": target_surface,
        "language": eff_lang,
        "audit_score": audit_report["score"],
        "fsm_passed": fsm_report["passed"],
        "rules_passed": rule_audit["passed"],
        "preserved": preservation["preserved"],
        "ste100_passed": ste100_report["passed"] if ste100_report is not None else None,
        "polished_sha256": hashlib.sha256(polished.text.encode("utf-8")).hexdigest(),
    }

    return {
        "bypassed": False,
        "passed": bool(audit_report["passed"]) and bool(fsm_report["passed"]),
        "stages_executed": stages_executed,
        "polished_text": polished.text,
        "removed_spans": list(polished.removed_spans),
        "blueprint": blueprint,
        "ste100": ste100_report,
        "audit": audit_report,
        "rule_audit": rule_audit,
        "preservation": preservation,
        "fsm": fsm_report,
        "svg": svg,
        "receipt_sha256": _compute_receipt_sha256(receipt_body),
    }
