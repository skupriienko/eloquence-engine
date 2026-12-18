"""Universal Clean-Room Rhetorical Rules, Structural Detectors & Semantic Preservation (`eloquence-engine v2.4.0`)."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from .locales import detect_language


@dataclass(frozen=True, slots=True)
class RhetoricalRule:
    """Immutable universal rhetorical or editorial rule."""

    rule_id: str
    family: str
    title: str
    axiom: str
    anti_pattern: str
    surfaces: tuple[str, ...]
    intents: tuple[str, ...]
    languages: tuple[str, ...]
    check_id: str
    severity: str = "medium"

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "family": self.family,
            "title": self.title,
            "axiom": self.axiom,
            "anti_pattern": self.anti_pattern,
            "surfaces": list(self.surfaces),
            "intents": list(self.intents),
            "languages": list(self.languages),
            "check_id": self.check_id,
            "severity": self.severity,
        }


def _rule(
    idx: int,
    family: str,
    title: str,
    axiom: str,
    anti_pattern: str,
    surfaces: tuple[str, ...],
    intents: tuple[str, ...],
    languages: tuple[str, ...],
    check_id: str,
    severity: str = "medium",
) -> RhetoricalRule:
    return RhetoricalRule(
        rule_id=f"URR-{idx:03d}",
        family=family,
        title=title,
        axiom=axiom,
        anti_pattern=anti_pattern,
        surfaces=surfaces,
        intents=intents,
        languages=languages,
        check_id=check_id,
        severity=severity,
    )


_ALL_WRITTEN: tuple[str, ...] = (
    "email",
    "slack_messengers",
    "social_media_post",
    "article",
    "book",
    "research",
    "encyclopedic_article",
    "ai_chat_response",
    "website",
    "github_readme",
    "rfc_adr_memo",
    "docs_runbook",
    "personal_note",
    "executive_brief",
    "legal_forensic_brief",
)

UNIVERSAL_RHETORICAL_RULES: tuple[RhetoricalRule, ...] = (
    # 1. classical_arrangement (5)
    _rule(
        1,
        "classical_arrangement",
        "Lock Rhetorical Genus Before Drafting",
        "Classify judicial (past fact), deliberative (future choice), or epideictic (shared values) before styling prose.",
        "Mixing blame into a forward-looking technical RFC.",
        ("speech", "rfc_adr_memo", "legal_forensic_brief", "article"),
        ("persuade_decide", "defend_rebut"),
        ("all",),
        "fsm_reachability",
        "high",
    ),
    _rule(
        2,
        "classical_arrangement",
        "Isolate Status Causae",
        "Pinpoint whether dispute turns on fact, definition, justification, or jurisdiction.",
        "Arguing trade-offs before agreeing on timeline facts.",
        ("legal_forensic_brief", "rfc_adr_memo", "article"),
        ("defend_rebut", "persuade_decide"),
        ("all",),
        "bluf_opening",
        "high",
    ),
    _rule(
        3,
        "classical_arrangement",
        "Nestorian Proof Ordering",
        "Place strongest proof first, supportive proofs middle, and decisive proof last.",
        "Burying the decisive benchmark on the final page.",
        ("speech", "rfc_adr_memo", "executive_brief", "legal_forensic_brief"),
        ("persuade_decide", "defend_rebut"),
        ("all",),
        "fsm_monotonic_arc",
        "high",
    ),
    _rule(
        4,
        "classical_arrangement",
        "Cap Partitio Roadmap to 3-5 Pillars",
        "Listeners track at most 3 to 5 explicit structural pillars.",
        "Announcing a 12-item agenda.",
        ("speech", "presentation", "rfc_adr_memo", "research"),
        ("inform_explain", "persuade_decide"),
        ("all",),
        "list_density_guard",
        "medium",
    ),
    _rule(
        5,
        "classical_arrangement",
        "Place Key Insight in Sentence Clausula",
        "Land the highest-value concept at the closing stress position of key sentences.",
        "Trailing off on weak prepositional modifiers.",
        ("speech", "article", "book", "social_media_post"),
        ("inspire_storytell", "inform_explain"),
        ("all",),
        "clausula_stress_check",
        "medium",
    ),
    # 2. forensic_inquiry (5)
    _rule(
        6,
        "forensic_inquiry",
        "One Fact Per Inquiry Question",
        "Split compound audit questions into atomic single-fact checks.",
        "Asking multi-clause questions that invite evasion.",
        ("legal_forensic_brief", "rfc_adr_memo", "ai_chat_response"),
        ("defend_rebut", "review_critique"),
        ("all",),
        "single_claim_atomicity",
        "high",
    ),
    _rule(
        7,
        "forensic_inquiry",
        "Extrinsic Evidence Before Analogy",
        "Logs, contracts, and primary measurements anchor interpretive analogies.",
        "Masking missing metrics with metaphors.",
        ("research", "encyclopedic_article", "rfc_adr_memo", "executive_brief", "legal_forensic_brief"),
        ("persuade_decide", "defend_rebut", "synthesise_research"),
        ("all",),
        "citation_evidence_guard",
        "high",
    ),
    _rule(
        8,
        "forensic_inquiry",
        "Stop When the Point Is Won",
        "Cut redundant summary paragraphs once the decisive proof lands.",
        "Over-explaining after establishing the point.",
        ("legal_forensic_brief", "email", "ai_chat_response"),
        ("defend_rebut", "persuade_decide"),
        ("all",),
        "paragraph_word_ceiling",
        "medium",
    ),
    _rule(
        9,
        "forensic_inquiry",
        "Measured Restraint in High-Stakes Indictments",
        "Calm factual precision carries higher authority than dramatic adjectives.",
        "Inflating severe findings with exclamation marks.",
        ("legal_forensic_brief", "executive_brief", "research", "encyclopedic_article"),
        ("defend_rebut", "inform_explain", "synthesise_research"),
        ("all",),
        "significance_inflation",
        "high",
    ),
    _rule(
        10,
        "forensic_inquiry",
        "Preempt Major Objections Systematically",
        "Address known institutional or technical risks in a dedicated trade-offs section.",
        "Ignoring obvious objections hoping reviewers miss them.",
        ("rfc_adr_memo", "legal_forensic_brief", "research"),
        ("persuade_decide", "defend_rebut"),
        ("all",),
        "steelman_concession_check",
        "high",
    ),
    # 3. logical_proof (5)
    _rule(
        11,
        "logical_proof",
        "Freeze Exact Thesis (Law of Identity)",
        "Keep the central proposition and key terms invariant throughout the text.",
        "Silently shifting terms mid-argument.",
        ("rfc_adr_memo", "research", "encyclopedic_article", "legal_forensic_brief", "article"),
        ("defend_rebut", "persuade_decide", "synthesise_research"),
        ("all",),
        "throughline_lock",
        "high",
    ),
    _rule(
        12,
        "logical_proof",
        "Zero Self-Contradiction",
        "Ensure summary promises match detailed constraints and breaking-change notes.",
        "Promising zero impact while removing flags.",
        ("rfc_adr_memo", "docs_runbook", "executive_brief"),
        ("inform_explain", "persuade_decide", "review_critique"),
        ("all",),
        "negation_consistency_check",
        "high",
    ),
    _rule(
        13,
        "logical_proof",
        "Sufficient Reason for Normative Claims",
        "Attach empirical numbers or deductive premises to every superiority claim.",
        "Asserting 'X is faster' with no baseline.",
        ("research", "encyclopedic_article", "rfc_adr_memo", "executive_brief", "website"),
        ("persuade_decide", "synthesise_research"),
        ("all",),
        "superlative_without_proof",
        "high",
    ),
    _rule(
        14,
        "logical_proof",
        "Single-Basis MECE Classification",
        "Partition lists and tables along one shared classification criterion.",
        "Mixing languages, cloud hosts, and teams in one column.",
        ("rfc_adr_memo", "presentation", "research", "encyclopedic_article", "executive_brief"),
        ("inform_explain", "synthesise_research"),
        ("all",),
        "mece_axis_check",
        "medium",
    ),
    _rule(
        15,
        "logical_proof",
        "Steelman Before Refutation",
        "State the strongest version of an opposing view before refuting its weak premise.",
        "Attacking a weak caricature.",
        ("rfc_adr_memo", "legal_forensic_brief", "article"),
        ("defend_rebut", "review_critique"),
        ("all",),
        "steelman_concession_check",
        "high",
    ),
    # 4. narrative_tension (5)
    _rule(
        16,
        "narrative_tension",
        "Single Throughline <= 15 Words",
        "Every essay, talk, or post must serve one memorable core idea.",
        "Cramming three unrelated announcements into one post.",
        ("speech", "social_media_post", "article", "presentation"),
        ("inspire_storytell", "persuade_decide"),
        ("all",),
        "throughline_lock",
        "high",
    ),
    _rule(
        17,
        "narrative_tension",
        "Gift Over Pitch Framing",
        "Lead with a usable insight or relief for the reader rather than self-promotion.",
        "Opening with 'We are thrilled to announce...'",
        ("speech", "social_media_post", "website", "email"),
        ("inspire_storytell", "persuade_decide"),
        ("all",),
        "ai_slop_detected",
        "high",
    ),
    _rule(
        18,
        "narrative_tension",
        "Turn Scenes on Value Shifts",
        "Narrative sections must pivot on an obstacle or surprise rather than flat chronology.",
        "Listing 'and then we did X' with zero tension.",
        ("speech", "book", "social_media_post", "article"),
        ("inspire_storytell",),
        ("all",),
        "narrative_turn_check",
        "medium",
    ),
    _rule(
        19,
        "narrative_tension",
        "Open the Expectation-vs-Reality Gap",
        "Story momentum ignites where a rational action hits an unexpected failure.",
        "Skipping straight to the happy result.",
        ("speech", "social_media_post", "article", "book"),
        ("inspire_storytell", "inform_explain"),
        ("all",),
        "narrative_turn_check",
        "medium",
    ),
    _rule(
        20,
        "narrative_tension",
        "Curiosity Tension Before Definition",
        "Open public essays with a concrete scene or paradox before formal taxonomy.",
        "Starting essays with a dictionary definition.",
        ("article", "speech", "social_media_post", "website"),
        ("inspire_storytell", "inform_explain"),
        ("all",),
        "hook_length_check",
        "high",
    ),
    # 5. calibrated_dialogue (5)
    _rule(
        21,
        "calibrated_dialogue",
        "Tactical Empathy Before Persuasion",
        "Articulate the counterpart's constraints accurately before proposing terms.",
        "Pushing demands while the other side feels unheard.",
        ("email", "slack_messengers", "personal_note"),
        ("negotiate_align",),
        ("all",),
        "calibrated_empathy_check",
        "high",
    ),
    _rule(
        22,
        "calibrated_dialogue",
        "Calibrated How/What Over Accusatory Why",
        "Replace blame-triggering 'Why didn't you...' with collaborative 'What/How' questions.",
        "Asking accusatory 'Why' questions in team threads.",
        ("email", "slack_messengers", "personal_note", "ai_chat_response"),
        ("negotiate_align", "review_critique"),
        ("all",),
        "why_accusatory_question",
        "high",
    ),
    _rule(
        23,
        "calibrated_dialogue",
        "Paraphrase Intent Before Critiquing",
        "Restate the author's goal in one crisp sentence before listing defects.",
        "Critiquing a strawman reading.",
        ("slack_messengers", "email", "ai_chat_response", "personal_note"),
        ("negotiate_align", "review_critique"),
        ("all",),
        "steelman_concession_check",
        "medium",
    ),
    _rule(
        24,
        "calibrated_dialogue",
        "Gricean Cooperative Precision",
        "Provide exact truth, sufficient detail, strict relevance, and zero obscurity.",
        "Padding short answers with generic disclaimers.",
        ("ai_chat_response", "slack_messengers", "email", "docs_runbook"),
        ("inform_explain", "instruct_guide"),
        ("all",),
        "rlhf_throat_clearing",
        "high",
    ),
    _rule(
        25,
        "calibrated_dialogue",
        "Single-Message Context and Ask",
        "Bundle greeting, context, and concrete ask into one asynchronous message.",
        "Sending bare 'Hi' pings across chat.",
        ("slack_messengers", "email"),
        ("inform_explain", "instruct_guide", "negotiate_align"),
        ("all",),
        "single_message_ask_check",
        "high",
    ),
    # 6. evidence_led_copy (5)
    _rule(
        26,
        "evidence_led_copy",
        "Specific Numbers Beat Superlatives",
        "Replace unproven adjectives ('blazingly fast', 'best-in-class') with measured deltas.",
        "Using hype adjectives with zero metrics.",
        ("website", "github_readme", "email", "executive_brief", "social_media_post"),
        ("persuade_decide", "inform_explain"),
        ("all",),
        "superlative_without_proof",
        "high",
    ),
    _rule(
        27,
        "evidence_led_copy",
        "Reason-Why Mechanism",
        "Follow every benefit claim with the concrete mechanism that produces it.",
        "Listing five benefit bullets with zero 'because'.",
        ("website", "github_readme", "rfc_adr_memo", "executive_brief"),
        ("persuade_decide", "inform_explain"),
        ("all",),
        "evidence_mechanism_takeaway",
        "high",
    ),
    _rule(
        28,
        "evidence_led_copy",
        "Headline Delivers Reader Value",
        "Write concrete headlines that state the outcome or fact rather than vague labels.",
        "Titling articles 'Introduction' or 'Overview'.",
        ("article", "website", "github_readme", "email"),
        ("inform_explain", "persuade_decide"),
        ("all",),
        "topic_title_slide_without_assertion",
        "high",
    ),
    _rule(
        29,
        "evidence_led_copy",
        "Short Concrete First Sentence",
        "Keep sentence 1 crisp and concrete so the reader glides into sentence 2.",
        "Opening with a 60-word abstract preamble.",
        ("article", "website", "social_media_post", "email"),
        ("inspire_storytell", "persuade_decide"),
        ("all",),
        "hook_length_check",
        "medium",
    ),
    _rule(
        30,
        "evidence_led_copy",
        "Explicit 'When NOT to Use' Boundaries",
        "State exact limits and exclusions to eliminate hype skepticism.",
        "Claiming a tool solves every problem universally.",
        ("github_readme", "docs_runbook", "rfc_adr_memo", "ai_chat_response"),
        ("inform_explain", "persuade_decide"),
        ("all",),
        "when_not_to_use_present",
        "high",
    ),
    # 7. visual_assertion (5)
    _rule(
        31,
        "visual_assertion",
        "Assertion-Evidence Slide Headlines",
        "Frame presentation slide titles as complete factual sentences (<= 15 words).",
        "Using 1-word topic titles like 'Results'.",
        ("presentation", "research"),
        ("inform_explain", "persuade_decide"),
        ("all",),
        "topic_title_slide_without_assertion",
        "high",
    ),
    _rule(
        32,
        "visual_assertion",
        "Pyramid BLUF Decision First",
        "State the governing recommendation in the first two lines of executive documents.",
        "Hiding the decision until the final paragraph.",
        ("email", "executive_brief", "rfc_adr_memo", "presentation"),
        ("persuade_decide", "inform_explain"),
        ("all",),
        "bluf_opening",
        "high",
    ),
    _rule(
        33,
        "visual_assertion",
        "Evidence -> Mechanism -> Takeaway Triad",
        "Frame analytical conclusions in three explicit beats: fact, cause, decision.",
        "Dumping raw metrics without next actions.",
        ("ai_chat_response", "research", "executive_brief", "article"),
        ("inform_explain", "synthesise_research", "persuade_decide"),
        ("all",),
        "conclusion_framing_ok",
        "high",
    ),
    _rule(
        34,
        "visual_assertion",
        "Tables for Parallel Trade-Offs",
        "Use compact tables when comparing >= 3 parallel options across shared criteria.",
        "Writing repetitive prose paragraphs for 4 options.",
        ("rfc_adr_memo", "research", "ai_chat_response", "docs_runbook"),
        ("persuade_decide", "synthesise_research"),
        ("all",),
        "table_comparison_check",
        "medium",
    ),
    _rule(
        35,
        "visual_assertion",
        "Avoid Bold-Lead-In Bullet Monotony",
        "Do not format every paragraph as '- **Aspect:** explanation'.",
        "Stacking 5+ consecutive bold-prefixed bullets.",
        ("article", "book", "social_media_post", "email"),
        ("inform_explain", "inspire_storytell"),
        ("all",),
        "bold_lead_in_bullet_monotony",
        "high",
    ),
    # 8. cognitive_economy_cohesion (5)
    _rule(
        36,
        "cognitive_economy_cohesion",
        "Omit Needless Words",
        "Strip multi-word filler ('in order to', 'at this point in time', 'the fact that').",
        "Padding clauses with prepositional bloat.",
        _ALL_WRITTEN,
        ("inform_explain", "instruct_guide", "persuade_decide"),
        ("all",),
        "bureaucratic_jargon",
        "high",
    ),
    _rule(
        37,
        "cognitive_economy_cohesion",
        "Characters as Subjects, Actions as Verbs",
        "Turn zombie nominalizations back into finite active verbs.",
        "Writing 'the implementation of the migration was performed'.",
        ("article", "research", "encyclopedic_article", "rfc_adr_memo", "book", "email"),
        ("inform_explain", "persuade_decide", "synthesise_research"),
        ("all",),
        "bureaucratic_jargon",
        "high",
    ),
    _rule(
        38,
        "cognitive_economy_cohesion",
        "Old -> New Sentence Cohesion",
        "Open each sentence with known context and place new information at the end.",
        "Jumping abruptly between unrelated sentence subjects.",
        ("article", "book", "research", "encyclopedic_article", "rfc_adr_memo"),
        ("inform_explain", "synthesise_research"),
        ("all",),
        "old_new_cohesion_check",
        "medium",
    ),
    _rule(
        39,
        "cognitive_economy_cohesion",
        "Deliberate Sentence Burstiness",
        "Vary sentence lengths (sigma >= 2.8) between short punches and medium builds.",
        "Generating uniform 16-word sentences back-to-back.",
        ("article", "book", "speech", "social_media_post", "website"),
        ("inspire_storytell", "inform_explain"),
        ("all",),
        "low_sentence_cadence_variance",
        "high",
    ),
    _rule(
        40,
        "cognitive_economy_cohesion",
        "Cap Paragraphs at <= 95 Words",
        "Split dense screen walls at natural topic shifts.",
        "Publishing 180-word unbroken blocks.",
        ("email", "website", "article", "encyclopedic_article", "github_readme", "rfc_adr_memo", "ai_chat_response"),
        ("inform_explain", "persuade_decide", "instruct_guide", "synthesise_research"),
        ("all",),
        "wall_of_text_paragraph",
        "high",
    ),
    # 9. euphony_active_verbs (5)
    _rule(
        41,
        "euphony_active_verbs",
        "Phonotactic Euphony Alternation",
        "Alternate vowel/consonant boundary particles cleanly to avoid hiatus or consonant clusters.",
        "Writing awkward vowel/consonant clashes.",
        ("article", "encyclopedic_article", "speech", "book", "email", "social_media_post"),
        ("inform_explain", "inspire_storytell", "synthesise_research"),
        ("uk",),
        "euphony_clash",
        "high",
    ),
    _rule(
        42,
        "euphony_active_verbs",
        "Active Finite Clauses Over Calqued Participles",
        "Prefer native relative clauses or finite verbs over calqued active participles.",
        "Overusing bureaucratic '-учий/-ючий' forms.",
        ("article", "research", "encyclopedic_article", "rfc_adr_memo", "email"),
        ("inform_explain", "persuade_decide", "synthesise_research"),
        ("uk",),
        "bureaucratic_jargon",
        "high",
    ),
    _rule(
        43,
        "euphony_active_verbs",
        "Break Genitive Noun Chains",
        "Replace chains of 3+ genitive abstract nouns with active verbs.",
        "Stacking abstract nouns in bureaucratic reports.",
        ("article", "rfc_adr_memo", "research", "encyclopedic_article", "email"),
        ("inform_explain", "instruct_guide", "synthesise_research"),
        ("uk", "en"),
        "genitive_noun_chain_overload",
        "high",
    ),
    _rule(
        44,
        "euphony_active_verbs",
        "Active Voice Over Needless Passive",
        "Name the actor and active verb unless the actor is genuinely unknown.",
        "Writing 'logs were analyzed by the worker'.",
        ("article", "encyclopedic_article", "book", "email", "rfc_adr_memo", "docs_runbook"),
        ("inform_explain", "instruct_guide", "synthesise_research"),
        ("all",),
        "passive_voice_overload",
        "medium",
    ),
    _rule(
        45,
        "euphony_active_verbs",
        "Authentic Vocative Direct Address",
        "Use proper vocative inflections in direct personal greetings where the language requires them.",
        "Using nominative forms in direct Ukrainian address.",
        ("email", "slack_messengers", "speech", "personal_note"),
        ("negotiate_align", "inform_explain"),
        ("uk",),
        "vocative_case_check",
        "medium",
    ),
    # 10. synthetic_slop_firewall (5)
    _rule(
        46,
        "synthetic_slop_firewall",
        "Strip RLHF Openers and Closers",
        "Delete chatbot throat-clearing ('Certainly!', 'Let's dive in', 'I hope this helps!').",
        "Starting answers with sycophantic filler.",
        ("ai_chat_response", "email", "article", "social_media_post", "docs_runbook"),
        ("inform_explain", "instruct_guide"),
        ("all",),
        "rlhf_throat_clearing",
        "high",
    ),
    _rule(
        47,
        "synthetic_slop_firewall",
        "Eliminate Contrastive Reversal Pivots",
        "Cut formulaic 'It's not just X, it's Y' reversals in favor of direct claims.",
        "Repeating 'Not just A, but B' crutches.",
        ("article", "social_media_post", "website", "email", "speech"),
        ("inform_explain", "persuade_decide", "inspire_storytell"),
        ("all",),
        "contrastive_reversal_pivot",
        "high",
    ),
    _rule(
        48,
        "synthetic_slop_firewall",
        "Remove Rule-of-Three Padding & Sycophantic Wrap-Ups",
        "Cut mechanical synonym triads and 'In conclusion,' signposts.",
        "Padding sentences with 3 abstract adjectives.",
        ("article", "website", "social_media_post", "ai_chat_response"),
        ("inform_explain", "persuade_decide"),
        ("all",),
        "rule_of_three_padding",
        "medium",
    ),
    _rule(
        49,
        "synthetic_slop_firewall",
        "Ban Vague Weasel Attribution",
        "Replace 'experts agree' or 'studies show' with exact named sources.",
        "Citing unnamed 'industry observers'.",
        ("research", "encyclopedic_article", "article", "rfc_adr_memo", "executive_brief"),
        ("synthesise_research", "persuade_decide", "defend_rebut", "inform_explain"),
        ("all",),
        "weasel_vague_attribution",
        "high",
    ),
    _rule(
        50,
        "synthetic_slop_firewall",
        "Honor Voice Protect-List & Semantic Preservation",
        "Respect protect_terms and verify zero dropped numbers, code spans, URLs, or negations.",
        "Dropping '420 ms' or 'never' during rewriting.",
        _ALL_WRITTEN,
        ("inform_explain", "instruct_guide", "synthesise_research"),
        ("all",),
        "semantic_preservation",
        "critical",
    ),
    # 11. spatial_prosodic_delivery (5)
    _rule(
        51,
        "spatial_prosodic_delivery",
        "Prioritize Ordered Idea Beats Over Verbatim Script",
        "Anchor live talks to ordered spatial loci rather than brittle word-for-word memorization.",
        "Freezing when one word slips on stage.",
        ("speech", "presentation"),
        ("inspire_storytell", "defend_rebut"),
        ("all",),
        "memory_palace_loci",
        "medium",
    ),
    _rule(
        52,
        "spatial_prosodic_delivery",
        "Calibrate Spoken Pacing to 125-145 WPM",
        "Time spoken scripts to ~135 WPM with breath resets.",
        "Rushing dense slides at 190 WPM.",
        ("speech", "presentation"),
        ("inspire_storytell", "inform_explain"),
        ("all",),
        "spoken_cadence_budget",
        "medium",
    ),
    _rule(
        53,
        "spatial_prosodic_delivery",
        "Use Deliberate Pauses Over Fillers",
        "Mark 1.5-2.0s silent pauses around pivotal claims.",
        "Filling breath gaps with 'um' or 'so'.",
        ("speech",),
        ("inspire_storytell", "persuade_decide"),
        ("all",),
        "delivery_score_markup",
        "medium",
    ),
    _rule(
        54,
        "spatial_prosodic_delivery",
        "Lower Volume on Pivotal Lines",
        "Pull audience attention inward via quiet contrast rather than shouting.",
        "Monotone shouting across conclusions.",
        ("speech",),
        ("inspire_storytell", "negotiate_align"),
        ("all",),
        "delivery_score_markup",
        "low",
    ),
    _rule(
        55,
        "spatial_prosodic_delivery",
        "Suppress Stage Cues in Written Technical Specs",
        "Keep vocal/delivery markup out of RFCs, runbooks, and READMEs.",
        "Putting '[PAUSE]' inside an ADR.",
        ("docs_runbook", "github_readme", "rfc_adr_memo", "email"),
        ("instruct_guide", "inform_explain"),
        ("all",),
        "surface_mode_isolation",
        "high",
    ),
    # 12. controlled_technical_editorial (5)
    _rule(
        56,
        "controlled_technical_editorial",
        "Separate Observed Facts from Inferences",
        "Distinguish direct measurements from extrapolated conclusions.",
        "Presenting synthetic microtests as universal proof.",
        ("research", "encyclopedic_article", "rfc_adr_memo", "article", "ai_chat_response"),
        ("synthesise_research", "inform_explain"),
        ("all",),
        "evidence_mechanism_takeaway",
        "high",
    ),
    _rule(
        57,
        "controlled_technical_editorial",
        "Context-Gated Controlled Technical English",
        "Activate strict <=20w/<=25w controlled prose only on English operational specs and runbooks.",
        "Applying rigid STE sentence caps to speeches or non-English prose.",
        ("docs_runbook", "rfc_adr_memo", "github_readme"),
        ("instruct_guide", "inform_explain"),
        ("en",),
        "ste100_context_gate",
        "high",
    ),
    _rule(
        58,
        "controlled_technical_editorial",
        "One Instruction Per Procedural Step",
        "Put exactly one imperative action per numbered step (<= 20 words).",
        "Combining three conditional actions in one 35-word sentence.",
        ("docs_runbook", "github_readme"),
        ("instruct_guide",),
        ("en",),
        "ste100_compliance",
        "high",
    ),
    _rule(
        59,
        "controlled_technical_editorial",
        "Isolate Write, Edit, Proofread, and Review Modes",
        "Proofreading preserves voice with minimal diff; reviewing diagnoses defects without hijacking style.",
        "Rewriting personal voice when asked only to proofread.",
        ("article", "book", "research", "encyclopedic_article", "email", "docs_runbook"),
        ("review_critique", "inform_explain", "synthesise_research"),
        ("all",),
        "task_mode_discipline",
        "medium",
    ),
    _rule(
        60,
        "controlled_technical_editorial",
        "Bypass Machine-Wire Formats Immediately",
        "Never apply prose cadence or rhetorical rewriting to JSON-RPC, Protobuf, SQL, or hashes.",
        "Rewriting wire schemas to sound conversational.",
        ("ai_chat_response", "docs_runbook"),
        ("inform_explain", "instruct_guide"),
        ("all",),
        "wire_boundary_guard",
        "critical",
    ),
    _rule(
        61,
        "classical_arrangement",
        "Genus-Differentia Encyclopedic Lead",
        "Open reference entries directly with an Aristotelian Genus + Differentia definition instead of narrative hooks.",
        "Starting an encyclopedia entry with a rhetorical question or story.",
        ("encyclopedic_article",),
        ("inform_explain", "synthesise_research"),
        ("all",),
        "encyclopedic_missing_definition_lead",
        "high",
    ),
    _rule(
        62,
        "controlled_technical_editorial",
        "Third-Person Encyclopedic Neutrality",
        "Maintain impersonal third-person register without 1st/2nd-person pronouns or evaluative panegyrics.",
        "Inserting 'we', 'our', or promotional adjectives in reference entries.",
        ("encyclopedic_article",),
        ("inform_explain", "synthesise_research"),
        ("all",),
        "encyclopedic_neutrality_violation",
        "high",
    ),
    _rule(
        63,
        "euphony_active_verbs",
        "Encyclopedic Typography & En-Dash Range Discipline",
        "Use em-dash (—) for clauses, en-dash (–) for year/number ranges, and locale guillemets («...»).",
        "Using ASCII hyphens in year ranges (1991-2024) or straight quotes.",
        ("encyclopedic_article",),
        ("inform_explain", "synthesise_research"),
        ("uk",),
        "encyclopedic_typography_discipline",
        "medium",
    ),
    _rule(
        64,
        "controlled_technical_editorial",
        "Encyclopedic Empirical Canon & Zero-Calque Discipline",
        "Eliminate calques, kantseliaryt, and filler stop-words in favor of empirical reference phrasing.",
        "Using calqued idioms or subjective filler in reference articles.",
        ("encyclopedic_article",),
        ("inform_explain", "synthesise_research"),
        ("uk",),
        "encyclopedic_antipattern_guard",
        "high",
    ),
)

_RULE_OF_THREE_RE = re.compile(
    r"\b(?:[a-z]{4,18}|[а-яіїєґ]{4,18}),\s+(?:[a-z]{4,18}|[а-яіїєґ]{4,18}),\s+(?:and|or|та|і|або)\s+(?:[a-z]{4,18}|[а-яіїєґ]{4,18})\b",
    re.IGNORECASE,
)
_BOLD_BULLET_RE = re.compile(r"^\s*[-*]\s+\*\*[^*\n]{1,60}:\*\*", re.MULTILINE)
_WEASEL_RE = re.compile(
    r"\b(?:experts\s+agree|studies\s+show|researchers\s+say|industry\s+observers|everybody\s+knows|"
    r"як\s+відомо\s+всім|численні\s+дослідження|експерти\s+погоджуються|науковці\s+довели)\b",
    re.IGNORECASE,
)
_GENITIVE_CHAIN_RE = re.compile(
    r"\b(?:[а-яіїєґ]{4,}(?:ння|ття|сті|ції|ства)\s+){3,}[а-яіїєґ]{4,}\b",
    re.IGNORECASE,
)
_SUPERLATIVE_RE = re.compile(
    r"\b(?:best-in-class|world-class|industry-leading|revolutionary|unmatched|fastest\s+ever|найкращий\s+у\s+світі)\b",
    re.IGNORECASE,
)
_WHY_ACCUSATORY_RE = re.compile(
    r"(?:^|[.!?]\s+)(?:why\s+(?:didn't|did\s+not|haven't|aren't|would\s+you)|чому\s+ви\s+не)\b[^?!.]*\?", re.IGNORECASE
)
_WRAPUP_CLOSER_RE = re.compile(
    r"\b(?:in\s+conclusion|ultimately,\s+it\s+is\s+clear|to\s+summarize,\s+by\s+leveraging|"
    r"на\s+завершення\s+слід\s+зазначити|підсумовуючи,\s+можна\s+стверджувати)\b",
    re.IGNORECASE,
)
_TOPIC_SLIDE_RE = re.compile(
    r"^#{1,3}\s+(?:agenda|introduction|overview|results|conclusion|summary|background)\s*$",
    re.IGNORECASE | re.MULTILINE,
)
_ENCYC_FIRST_PERSON_EN_RE = re.compile(r"\b(?:i|we|our|us|you|your|my)\b", re.IGNORECASE)
_ENCYC_FIRST_PERSON_UK_RE = re.compile(r"\b(?:ми|наш[аеіи]?|мені|нам|ви|ваш[аеіи]?)\b", re.IGNORECASE)
_ENCYC_DEF_LEAD_RE = re.compile(r"(?:—|--|\b(?:is|are|was|were|є|це)\b)", re.IGNORECASE)
_HEADING_LINE_RE = re.compile(r"^\s*(?:#{1,6}\s+|={2,6}[^=\n]+={2,6}\s*$)", re.MULTILINE)

_NUM_UNIT_RE = re.compile(r"\b\d+(?:[.,]\d+)?(?:\s*%|(?:\s*(?:ms|us|µs|s|kb|mb|gb|wpm))\b|\b)", re.IGNORECASE)
_CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
_URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
_NEG_RE = re.compile(r"\b(?:not|never|no|without|zero|neither|nor|не|ніколи|жоден|без)\b", re.IGNORECASE)


def _strip_frontmatter_and_code(text: str) -> str:
    body = text or ""
    if body.startswith("---\n"):
        idx = body.find("\n---\n", 4)
        if idx != -1:
            body = body[idx + 5 :]
    parts = body.split("```")
    return "\n".join(part for i, part in enumerate(parts) if i % 2 == 0)


def _mask_protected(text: str, protect_terms: Sequence[str]) -> str:
    masked = text
    for term in protect_terms:
        clean = (term or "").strip()
        if clean:
            masked = re.sub(re.escape(clean), " ", masked, flags=re.IGNORECASE)
    return masked


def select_applicable_rules(
    *,
    target_surface: str = "ai_chat_response",
    audience: str = "peer_colleague",
    intent: str = "inform_explain",
    usage_domain: str = "engineering_it",
    language: str = "en",
    family: str = "",
) -> list[dict[str, Any]]:
    """Select universal rhetorical rules matching the active 7-axis context."""
    _ = (audience, usage_domain)
    surf = (target_surface or "").strip().lower()
    goal = (intent or "").strip().lower()
    lang = "en" if language in ("", "auto") else language.strip().lower()
    fam = (family or "").strip().lower()

    matched: list[dict[str, Any]] = []
    for rule in UNIVERSAL_RHETORICAL_RULES:
        if fam and rule.family != fam:
            continue
        if surf and surf not in rule.surfaces:
            continue
        if goal and goal not in rule.intents:
            continue
        if "all" not in rule.languages and lang not in rule.languages:
            continue
        matched.append(rule.to_dict())
    return matched


def audit_rhetorical_rules(
    text: str,
    *,
    target_surface: str = "ai_chat_response",
    intent: str = "inform_explain",
    language: str = "auto",
    protect_terms: Sequence[str] = (),
) -> dict[str, Any]:
    """Run deterministic structural and rhetorical rule detectors on human prose."""
    raw = (text or "").strip()
    eff_lang = detect_language(raw, hint=language)
    prose = _mask_protected(_strip_frontmatter_and_code(raw), protect_terms)
    findings: list[dict[str, Any]] = []

    triads = _RULE_OF_THREE_RE.findall(prose)
    if len(triads) >= 1 and target_surface not in {"docs_runbook", "encyclopedic_article"}:
        findings.append(
            {
                "rule": "rule_of_three_padding",
                "severity": "medium",
                "count": len(triads),
                "detail": "Mechanical rule-of-three enumeration detected.",
            }
        )

    bold_bullets = _BOLD_BULLET_RE.findall(prose)
    if len(bold_bullets) >= 3 and target_surface not in {"docs_runbook"}:
        findings.append(
            {
                "rule": "bold_lead_in_bullet_monotony",
                "severity": "high",
                "count": len(bold_bullets),
                "detail": "3+ consecutive bold-lead-in bullets detected.",
            }
        )

    weasels = _WEASEL_RE.findall(prose)
    if weasels:
        findings.append(
            {
                "rule": "weasel_vague_attribution",
                "severity": "high",
                "count": len(weasels),
                "detail": f"Vague attribution detected ({weasels[0]}).",
            }
        )

    gen_chains = _GENITIVE_CHAIN_RE.findall(prose)
    if gen_chains:
        findings.append(
            {
                "rule": "genitive_noun_chain_overload",
                "severity": "high",
                "count": len(gen_chains),
                "detail": "Nominalized noun chain detected; prefer finite verbs.",
            }
        )

    superlatives = _SUPERLATIVE_RE.findall(prose)
    if superlatives and not _NUM_UNIT_RE.search(prose):
        findings.append(
            {
                "rule": "superlative_without_proof",
                "severity": "high",
                "count": len(superlatives),
                "detail": "Unproven superlative without accompanying measurement.",
            }
        )

    why_qs = _WHY_ACCUSATORY_RE.findall(prose)
    if why_qs and intent in {"negotiate_align", "review_critique"}:
        findings.append(
            {
                "rule": "why_accusatory_question",
                "severity": "medium",
                "count": len(why_qs),
                "detail": "Accusatory 'Why' question; prefer calibrated 'What/How'.",
            }
        )

    if target_surface == "presentation":
        topic_heads = _TOPIC_SLIDE_RE.findall(prose)
        if topic_heads:
            findings.append(
                {
                    "rule": "topic_title_slide_without_assertion",
                    "severity": "high",
                    "count": len(topic_heads),
                    "detail": "Topic-label slide heading lacks full-sentence assertion.",
                }
            )

    wrapups = _WRAPUP_CLOSER_RE.findall(prose)
    if wrapups:
        findings.append(
            {
                "rule": "sycophantic_wrapup_closer",
                "severity": "high",
                "count": len(wrapups),
                "detail": "Mechanical conclusion signpost detected.",
            }
        )

    if target_surface == "encyclopedic_article":
        prose_no_quotes = re.sub(r'[«"“][^»"”]{0,200}[»"”]|\[[^\]\n]{1,250}\]', " ", prose)
        fp_pat = _ENCYC_FIRST_PERSON_UK_RE if eff_lang == "uk" else _ENCYC_FIRST_PERSON_EN_RE
        fp_hits = fp_pat.findall(prose_no_quotes)
        if fp_hits:
            findings.append(
                {
                    "rule": "encyclopedic_neutrality_violation",
                    "severity": "high",
                    "count": len(fp_hits),
                    "detail": f"First/second-person pronoun in encyclopedic entry ({fp_hits[0]}).",
                }
            )
        is_section_headed = bool(_HEADING_LINE_RE.match(prose))
        non_heading_prose = "\n".join(ln for ln in prose.splitlines() if not _HEADING_LINE_RE.match(ln))
        paras = [p.strip() for p in re.split(r"\n\s*\n", non_heading_prose) if p.strip()]
        first_para = paras[0] if paras else ""
        first_sent = re.split(r"(?<=[.!?])\s+", first_para)[0] if first_para else ""
        lead_window = "\n\n".join(paras[:2]) if is_section_headed else first_para
        if first_para and (first_sent.rstrip().endswith("?") or not _ENCYC_DEF_LEAD_RE.search(lead_window)):
            findings.append(
                {
                    "rule": "encyclopedic_missing_definition_lead",
                    "severity": "high",
                    "count": 1,
                    "detail": "Encyclopedic entry must open with a Genus + Differentia definition rather than a hook or question.",
                }
            )

    return {
        "passed": len(findings) == 0,
        "language": eff_lang,
        "target_surface": target_surface,
        "findings_count": len(findings),
        "findings": findings,
        "protect_terms_count": len([t for t in protect_terms if (t or "").strip()]),
    }


def verify_semantic_preservation(original_text: str, revised_text: str) -> dict[str, Any]:
    """Verify that rewriting preserved numeric facts, code spans, URLs, and negation polarity."""
    orig = _strip_frontmatter_and_code(original_text or "")
    rev = _strip_frontmatter_and_code(revised_text or "")

    orig_nums = {re.sub(r"\s+", "", m.lower()) for m in _NUM_UNIT_RE.findall(orig)}
    rev_nums = {re.sub(r"\s+", "", m.lower()) for m in _NUM_UNIT_RE.findall(rev)}
    missing_numbers = sorted(orig_nums - rev_nums)

    orig_code = set(_CODE_SPAN_RE.findall(orig))
    rev_code = set(_CODE_SPAN_RE.findall(rev))
    missing_code_spans = sorted(orig_code - rev_code)

    orig_urls = set(_URL_RE.findall(orig))
    rev_urls = set(_URL_RE.findall(rev))
    missing_urls = sorted(orig_urls - rev_urls)

    orig_negs = [m.lower() for m in _NEG_RE.findall(orig)]
    rev_negs = [m.lower() for m in _NEG_RE.findall(rev)]
    missing_negations = sorted(set(orig_negs) - set(rev_negs))

    preserved = not (missing_numbers or missing_code_spans or missing_urls or missing_negations)
    return {
        "preserved": preserved,
        "passed": preserved,
        "missing_numbers": missing_numbers,
        "missing_code_spans": missing_code_spans,
        "missing_urls": missing_urls,
        "missing_negations": missing_negations,
    }
