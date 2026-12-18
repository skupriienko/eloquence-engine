"""Universal 7-Axis Human Presentation & Classical Rhetoric Taxonomy (`eloquence-engine v2.0.0`)."""

from __future__ import annotations

from typing import Any

USAGE_DOMAINS: dict[str, dict[str, str]] = {
    "engineering_it": {
        "title": "Software Engineering, Systems & Architecture",
        "description": "Code reviews, RFC/ADR memos, runbooks, READMEs, postmortems, CLI/API docs.",
        "default_canon": "Elocutio + Dispositio + Controlled Technical Vocabulary",
    },
    "science_encyclopedia": {
        "title": "Science, Academic Research & Reference Works",
        "description": "IMRaD papers, encyclopedia entries, literature syntheses, research reports.",
        "default_canon": "Inventio + Status Causae + Formal Logic + Neutral NPOV",
    },
    "executive_business": {
        "title": "Executive Leadership, Strategy & Memos",
        "description": "Board updates, 1-page memos, 6-page narrative briefs, quarterly reviews.",
        "default_canon": "BLUF Decision-First + Kairos + Reader-Value Framing",
    },
    "negotiation_conflict": {
        "title": "Negotiation, Mediation & High-Stakes Alignment",
        "description": "Contract terms, scope disputes, incident de-escalation, stakeholder alignment.",
        "default_canon": "Principled Criteria + Calibrated Empathy + Open Inquiry",
    },
    "legal_forensic": {
        "title": "Forensic Oratory, Policy & Formal Rebuttal",
        "description": "Cross-examination, policy briefs, evidentiary filings, Q&A under pressure.",
        "default_canon": "Quintilian Status Causae + Thesis-Proof Rebuttal",
    },
    "public_media": {
        "title": "Public Speaking, Media, Social & Editorial Copy",
        "description": "Keynote talks, technical threads, web essays, landing pages, PR.",
        "default_canon": "Single Throughline + Living Cadence + Concrete Imagery",
    },
    "personal_mentorship": {
        "title": "Personal Notes, Friends, 1-on-1 & Mentorship",
        "description": "Warm messages to friends, coaching, constructive peer feedback, letters.",
        "default_canon": "Dialogic Presence + Active Listening + Natural Speech",
    },
    "pedagogy_training": {
        "title": "Teaching, Tutorials, Books & Curriculum",
        "description": "Monographs, workshops, task-oriented tutorials, mnemonic retention.",
        "default_canon": "Concrete-Before-Abstract + Method of Loci + Spaced Recall",
    },
}

AUDIENCE_ARCHETYPES: dict[str, dict[str, str]] = {
    "close_friend": {
        "tone": "Warm, unadorned, direct, zero corporate stiffness",
        "opening": "Personal observation or shared memory",
    },
    "peer_colleague": {
        "tone": "Respectful, concrete, high-signal, zero filler",
        "opening": "Exact shared context or technical friction",
    },
    "executive_board": {
        "tone": "BLUF-first, decision-oriented, quantified trade-offs",
        "opening": "Decision + financial/risk impact in <= 25 words",
    },
    "client_stakeholder": {
        "tone": "Clear, reassuring, outcome-focused, zero internal jargon",
        "opening": "Client outcome and current status",
    },
    "scientific_reviewer": {
        "tone": "Falsifiable, method-transparent, hedged accurately",
        "opening": "Gap in knowledge + hypothesis + method",
    },
    "general_web_reader": {
        "tone": "Scannable, story-led, vivid concrete nouns",
        "opening": "Human scene or counter-intuitive hook",
    },
    "conference_audience": {
        "tone": "Rhythmic, spoken-cadence, single throughline",
        "opening": "Unforgettable 15-second story or contrast",
    },
    "self_notes": {
        "tone": "Dense, associative, mnemonic loci + crisp action verbs",
        "opening": "Date + core thesis + next action",
    },
}

INTENT_GOALS: dict[str, str] = {
    "inform_explain": "Build an accurate mental model from concrete example to invariant rule.",
    "persuade_decide": "Move the reader to an explicit decision with clear trade-offs and 'When NOT to Use'.",
    "negotiate_align": "Preserve relationship while surfacing hidden constraints via calibrated open questions.",
    "defend_rebut": "Lock thesis, expose opponent premises, and cite falsifiable proof (Status Causae).",
    "inspire_storytell": "Create emotional resonance and a memorable insight via one clear throughline.",
    "instruct_guide": "Enable zero-ambiguity execution with preconditions, steps, and verification receipt.",
    "review_critique": "Separate structural defects from nitpicks with actionable before/after diffs.",
    "synthesise_research": "Reconcile primary sources, separate observed facts from inferences, and frame conclusions.",
}

TARGET_SURFACES: dict[str, dict[str, Any]] = {
    "email": {
        "max_words": 260,
        "min_sigma": 1.8,
        "mode": "written",
        "layout": "BLUF + 2-3 short paragraphs + explicit ask",
    },
    "slack_messengers": {
        "max_words": 140,
        "min_sigma": 1.5,
        "mode": "written",
        "layout": "No-hello single-message lead + bullets",
    },
    "social_media_post": {
        "max_words": 220,
        "min_sigma": 2.5,
        "mode": "written",
        "layout": "Hook <= 220 chars -> concrete scene -> takeaway",
    },
    "article": {
        "max_words": 2500,
        "min_sigma": 3.0,
        "mode": "written",
        "layout": "Throughline -> MECE sections -> conclusion",
    },
    "book": {
        "max_words": 8000,
        "min_sigma": 3.5,
        "mode": "written",
        "layout": "Narrative arc + concrete scenes + worked synthesis",
    },
    "research": {
        "max_words": 5000,
        "min_sigma": 3.0,
        "mode": "written",
        "layout": "IMRaD / Synthesis + Observed vs Inferred",
    },
    "encyclopedic_article": {
        "max_words": 2500,
        "min_sigma": 2.0,
        "mode": "written",
        "layout": "Genus-Differentia definition lead -> chronological/thematic synthesis -> verified bibliography",
    },
    "ai_chat_response": {
        "max_words": 900,
        "min_sigma": 1.8,
        "mode": "written",
        "layout": "Direct answer first -> evidence -> structured takeaway",
    },
    "speech": {
        "max_words": 2400,
        "min_sigma": 3.0,
        "mode": "spoken",
        "layout": "Exordium -> Narratio -> Confirmatio -> Peroratio + pause cues",
    },
    "presentation": {
        "max_words": 600,
        "min_sigma": 2.2,
        "mode": "visual_spoken",
        "layout": "Assertion headline + visual/table evidence",
    },
    "website": {
        "max_words": 1600,
        "min_sigma": 2.5,
        "mode": "written",
        "layout": "F-pattern scannability + value prop + proof",
    },
    "github_readme": {
        "max_words": 1200,
        "min_sigma": 1.5,
        "mode": "written",
        "layout": "One-liner -> architecture -> quickstart -> API",
    },
    "rfc_adr_memo": {
        "max_words": 1800,
        "min_sigma": 2.5,
        "mode": "written",
        "layout": "Context -> Decision -> Trade-offs -> Consequences",
    },
    "docs_runbook": {
        "max_words": 1500,
        "min_sigma": 1.8,
        "mode": "written",
        "layout": "Single-quadrant focus + exact commands + rollback",
    },
    "personal_note": {
        "max_words": 220,
        "min_sigma": 2.0,
        "mode": "written",
        "layout": "Warm opening -> core thought -> open question",
    },
    "executive_brief": {
        "max_words": 450,
        "min_sigma": 2.2,
        "mode": "written",
        "layout": "1-sentence verdict -> 3 metrics -> decision options",
    },
    "legal_forensic_brief": {
        "max_words": 3000,
        "min_sigma": 2.8,
        "mode": "written",
        "layout": "Status Causae -> Facts -> Legal Proof -> Relief Sought",
    },
}

INTERPERSONAL_MODES: tuple[str, ...] = ("dialogue", "negotiation", "debate_qa", "facilitation")
TASK_MODES: tuple[str, ...] = ("write", "edit", "proofread", "review")

RHETORICAL_CANONS: tuple[dict[str, str], ...] = (
    {
        "id": "inventio",
        "name": "Inventio (Invention)",
        "kind": "classical",
        "focus": "Throughline, Status Causae, Topica, Ethos/Pathos/Logos",
    },
    {
        "id": "dispositio",
        "name": "Dispositio (Arrangement)",
        "kind": "classical",
        "focus": "Exordium/BLUF, Narratio, Partitio, Nestorian Confirmatio, Peroratio",
    },
    {
        "id": "elocutio",
        "name": "Elocutio (Style)",
        "kind": "classical",
        "focus": "Purity/Euphony, Clarity, Aptum, concrete nouns, zero filler",
    },
    {
        "id": "memoria",
        "name": "Memoria (Memory)",
        "kind": "classical",
        "focus": "Method of Loci, Imagines Agentes, Quintus Locus",
    },
    {
        "id": "pronuntiatio",
        "name": "Pronuntiatio / Actio (Delivery)",
        "kind": "classical",
        "focus": "Breath, 125-145 WPM cadence, 4 pause types, Chironomia",
    },
    {
        "id": "kairos",
        "name": "Kairos (Timeliness)",
        "kind": "meta",
        "focus": "Timing, situational fitness, length budget",
    },
    {
        "id": "imitatio",
        "name": "Imitatio & Facilitas",
        "kind": "meta",
        "focus": "Classical master exemplars & deliberate practice",
    },
    {
        "id": "vir_bonus",
        "name": "Vir Bonus Dicendi Peritus",
        "kind": "meta",
        "focus": "Epistemic honesty, reader respect, zero manipulation",
    },
)

METHODOLOGIES: tuple[str, ...] = (
    "Single-Throughline & Reader-Gift Framing",
    "Quintilian Status Causae & 6-Part Dispositio",
    "Aristotelian Ethos, Pathos & Logos Balance",
    "Principled Negotiation & Calibrated Open Inquiry",
    "Formal Thesis-Proof & Fallacy Guard",
    "Gricean Cooperative Maxims (Quantity, Quality, Relation, Manner)",
    "Tension-Contrast Narrative Arc (Before -> Turn -> Resolution)",
    "Assertion-Evidence Visual Slide Design",
    "Topic-to-Stress (Old-to-New) Sentence Cohesion",
    "Sentence-Length Burstiness & Rhythm Contrast",
    "Progressive Audience Awareness Calibration",
    "Conclusion-First (BLUF) & SCQA Executive Framing",
    "Method of Loci & Vivid Spatial Anchoring",
    "Phonotactic Euphony & Active-Verb Discipline",
)

MACHINE_ONLY_EXCLUSIONS: tuple[str, ...] = (
    "json-rpc",
    "protobuf",
    "sql-ddl",
    "binary-wire",
    "raw-cli-telemetry",
    "cryptographic-hashes",
)


def get_taxonomy_catalog() -> dict[str, Any]:
    """Return full 7-Axis taxonomy summary and counts."""
    return {
        "version": "2.0.0",
        "usage_domains": USAGE_DOMAINS,
        "audience_archetypes": AUDIENCE_ARCHETYPES,
        "intent_goals": INTENT_GOALS,
        "target_surfaces": TARGET_SURFACES,
        "interpersonal_modes": list(INTERPERSONAL_MODES),
        "task_modes": list(TASK_MODES),
        "rhetorical_canons": list(RHETORICAL_CANONS),
        "methodologies": list(METHODOLOGIES),
        "machine_only_exclusions": list(MACHINE_ONLY_EXCLUSIONS),
        "counts": {
            "usage_domains": len(USAGE_DOMAINS),
            "audience_archetypes": len(AUDIENCE_ARCHETYPES),
            "intent_goals": len(INTENT_GOALS),
            "target_surfaces": len(TARGET_SURFACES),
            "interpersonal_modes": len(INTERPERSONAL_MODES),
            "task_modes": len(TASK_MODES),
            "rhetorical_canons": len(RHETORICAL_CANONS),
            "methodologies": len(METHODOLOGIES),
        },
    }
