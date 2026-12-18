"""7-Law Rhetorical Fuzz State Machine Engine (`eloquence-engine v2.4.0`)."""

from __future__ import annotations

import random
import re
from typing import Any

from .rust_bridge import _AI_SLOP_MARKERS

RHETORICAL_STATES: tuple[str, ...] = (
    "HOOK_BLUF",
    "CONTEXT",
    "EVIDENCE",
    "MECHANISM",
    "COUNTER_RISK",
    "TAKEAWAY_DECISION",
)

_ALLOWED_TRANSITIONS: dict[str, tuple[str, ...]] = {
    "HOOK_BLUF": ("HOOK_BLUF", "CONTEXT", "EVIDENCE", "MECHANISM", "COUNTER_RISK", "TAKEAWAY_DECISION"),
    "CONTEXT": ("CONTEXT", "EVIDENCE", "MECHANISM", "COUNTER_RISK", "TAKEAWAY_DECISION"),
    "EVIDENCE": ("EVIDENCE", "MECHANISM", "COUNTER_RISK", "TAKEAWAY_DECISION"),
    "MECHANISM": ("MECHANISM", "EVIDENCE", "COUNTER_RISK", "TAKEAWAY_DECISION"),
    "COUNTER_RISK": ("COUNTER_RISK", "MECHANISM", "TAKEAWAY_DECISION"),
    "TAKEAWAY_DECISION": ("TAKEAWAY_DECISION",),
}

_WIRE_PAYLOAD_RES: tuple[re.Pattern[str], ...] = (
    re.compile(r'^\s*\{\s*"jsonrpc"\s*:\s*"2\.0"', re.DOTALL),
    re.compile(r'^\s*syntax\s*=\s*"proto[23]"\s*;', re.MULTILINE),
    re.compile(r"^\s*(?:CREATE|ALTER|DROP)\s+(?:TABLE|INDEX|VIEW)\b", re.IGNORECASE | re.MULTILINE),
)

_TAKEAWAY_RE = re.compile(
    r"\b(?:next\s+step|action|recommend|deploy|ship|approve|verdict|takeaway|conclusion|рішення|крок|далі)\b",
    re.IGNORECASE,
)
_COUNTER_RE = re.compile(
    r"\b(?:however|risk|trade-off|tradeoff|caveat|limitation|downside|although|проте|ризик|але)\b",
    re.IGNORECASE,
)
_MECHANISM_RE = re.compile(
    r"\b(?:because|therefore|since|causes?|prevents?|rejects?|enables?|so\s+that|оскільки|тому\s+що|завдяки)\b",
    re.IGNORECASE,
)
_EVIDENCE_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:ms|us|s|%|x|kb|mb|gb|requests|errors|workers)\b|\b(?:1\d{3}|20\d{2})\b|\bevidence\b|\bmetric\b|\bbenchmark\b)",
    re.IGNORECASE,
)
_CONTEXT_RE = re.compile(
    r"\b(?:background|context|during|previously|currently|history|контекст|передумови|під\s+час)\b",
    re.IGNORECASE,
)
_BLUF_RE = re.compile(
    r"\b(?:decision|summary|bluf|tl;dr|we\s+added|we\s+shipped|we\s+fixed|підсумок|рішення)\b",
    re.IGNORECASE,
)
_HEADING_BLOCK_RE = re.compile(r"^\s*(?:#{1,6}\s+|={2,6}[^=\n]+={2,6}\s*$)", re.MULTILINE)
_ENCYC_OPEN_MARKERS: tuple[str, ...] = ("—", "--", " is ", " are ", " was ", " were ", " є ", " це ")


def is_machine_wire_payload(text: str) -> bool:
    """Detect raw machine-to-machine wire formats that must bypass prose rewriting."""
    stripped = (text or "").strip()
    if not stripped:
        return False
    return any(pat.search(stripped) for pat in _WIRE_PAYLOAD_RES)


def _classify_paragraph(paragraph: str, index: int, total: int) -> str:
    if total == 1:
        if _BLUF_RE.search(paragraph):
            return "HOOK_BLUF"
        if _EVIDENCE_RE.search(paragraph):
            return "EVIDENCE"
        return "HOOK_BLUF"
    if index == total - 1 and _TAKEAWAY_RE.search(paragraph):
        return "TAKEAWAY_DECISION"
    if _COUNTER_RE.search(paragraph):
        return "COUNTER_RISK"
    if _MECHANISM_RE.search(paragraph):
        return "MECHANISM"
    if _EVIDENCE_RE.search(paragraph):
        return "EVIDENCE"
    if _TAKEAWAY_RE.search(paragraph) and index > 0:
        return "TAKEAWAY_DECISION"
    if _CONTEXT_RE.search(paragraph):
        return "CONTEXT"
    if index == 0 or _BLUF_RE.search(paragraph):
        return "HOOK_BLUF"
    return "CONTEXT"


def audit_rhetorical_fsm(
    text: str,
    *,
    target_surface: str = "rfc_adr_memo",
    is_machine_wire: bool = False,
) -> dict[str, Any]:
    """Evaluate text against the 7-Law Rhetorical Finite State Machine."""
    clean = (text or "").strip()
    wire_detected = is_machine_wire or is_machine_wire_payload(clean)
    is_section_headed = bool(_HEADING_BLOCK_RE.match(clean))
    non_heading_clean = "\n".join(ln for ln in clean.splitlines() if not _HEADING_BLOCK_RE.match(ln))
    raw_paras = [p.strip() for p in re.split(r"\n\s*\n", clean) if p.strip()]
    paras = [p.strip() for p in re.split(r"\n\s*\n", non_heading_clean) if p.strip()]
    if not paras and raw_paras:
        paras = raw_paras

    states = [_classify_paragraph(p, i, len(paras)) for i, p in enumerate(paras)]
    state_set = set(states)
    lowered = clean.lower()

    lead_window = "\n\n".join(paras[:2]) if is_section_headed else (paras[0] if paras else "")
    law1_ok = bool(states) and (
        states[0] in {"HOOK_BLUF", "CONTEXT"}
        or (target_surface == "encyclopedic_article" and any(marker in lead_window for marker in _ENCYC_OPEN_MARKERS))
    )
    bluf_surfaces = {"rfc_adr_memo", "executive_brief", "email", "messenger_update", "incident_postmortem"}
    if target_surface in bluf_surfaces and len(states) >= 3:
        first_half = states[: max(2, (len(states) + 1) // 2)]
        law2_ok = "HOOK_BLUF" in first_half
    else:
        law2_ok = bool(states)
    law3_ok = "EVIDENCE" in state_set or bool(_EVIDENCE_RE.search(clean))
    law4_ok = (
        "MECHANISM" in state_set
        or bool(_MECHANISM_RE.search(clean))
        or len(states) <= 2
        or target_surface == "encyclopedic_article"
    )
    law5_ok = bool(states) and (
        states[-1] == "TAKEAWAY_DECISION"
        or bool(_TAKEAWAY_RE.search(paras[-1]))
        or (target_surface == "encyclopedic_article" and len(paras) >= 2)
    )
    law6_ok = not any(marker in lowered for marker in _AI_SLOP_MARKERS)
    law7_ok = not wire_detected

    laws = [
        {
            "id": "LAW_01_REACHABLE_OPENING",
            "passed": law1_ok,
            "detail": "Opening section must establish hook or context.",
        },
        {
            "id": "LAW_02_NO_BURIED_BLUF",
            "passed": law2_ok,
            "detail": "Bottom-line verdict must appear in the opening half.",
        },
        {
            "id": "LAW_03_EVIDENCE_GROUNDED",
            "passed": law3_ok,
            "detail": "Include observed metrics, facts, or concrete evidence.",
        },
        {
            "id": "LAW_04_CAUSAL_MECHANISM",
            "passed": law4_ok,
            "detail": "Explain causal mechanism linking evidence to outcome.",
        },
        {
            "id": "LAW_05_ACTIONABLE_PERORATIO",
            "passed": law5_ok,
            "detail": "Close with a concrete takeaway or next decision.",
        },
        {
            "id": "LAW_06_NO_SLOP_RELAPSE",
            "passed": law6_ok,
            "detail": "Zero RLHF throat-clearing or banned AI-slop markers.",
        },
        {
            "id": "LAW_07_WIRE_BOUNDARY_GUARD",
            "passed": law7_ok,
            "detail": "Never apply rhetorical rewriting to machine wire payloads.",
        },
    ]
    passed_count = sum(1 for law in laws if law["passed"])
    return {
        "passed": all(law["passed"] for law in laws),
        "score": round((passed_count / len(laws)) * 100.0, 1),
        "target_surface": target_surface,
        "states": states,
        "laws": laws,
    }


def fuzz_rhetorical_transitions(*, trials: int = 64, seed: int = 42) -> dict[str, Any]:
    """Deterministically fuzz rhetorical state transitions to verify zero deadlocks and invariant enforcement."""
    rng = random.Random(seed)  # noqa: S311  # nosec B311
    n_trials = max(1, int(trials))
    deadlocks = 0
    valid_paths = 0
    invalid_jumps_rejected = 0

    for _ in range(n_trials):
        cur = "HOOK_BLUF"
        steps = 0
        while cur != "TAKEAWAY_DECISION" and steps < 12:
            allowed = _ALLOWED_TRANSITIONS.get(cur, ())
            if not allowed:
                deadlocks += 1
                break
            candidate = rng.choice(RHETORICAL_STATES)
            if candidate not in allowed:
                invalid_jumps_rejected += 1
                cur = rng.choice(allowed)
            else:
                cur = candidate
            steps += 1
        if cur == "TAKEAWAY_DECISION" or _ALLOWED_TRANSITIONS.get(cur):
            valid_paths += 1
        else:
            deadlocks += 1

    return {
        "trials": n_trials,
        "seed": seed,
        "deadlocks": deadlocks,
        "valid_paths": valid_paths,
        "invalid_jumps_rejected": invalid_jumps_rejected,
    }
