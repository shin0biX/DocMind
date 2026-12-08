"""Component-level evidence status and coverage assessment for M6."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Literal

from app.services.citations import MARKER_RE
from app.services.decomposition import QuestionComponent, QuestionDecomposition
from app.services.retrieval import ComponentRetrievalResult, RetrievalBundle, Retrieved
from app.services.verify import ClaimCheck, _content_tokens, _stem, summarize

ComponentStatus = Literal[
    "supported",
    "partial",
    "unsupported",
    "not_answerable",
    "verification_failed",
    "failed",
]

AnswerStatus = Literal[
    "supported",
    "partial",
    "unsupported",
    "not_answerable",
    "verification_failed",
    "failed",
]

_ABSTAIN_SENTENCE_RE = re.compile(
    r"\b("
    r"not\s+(?:stated|specified|mentioned|provided|found|included|covered|disclosed|addressed)|"
    r"does\s+not\s+(?:state|specify|mention|provide|include|cover|disclose|contain)|"
    r"do\s+not\s+(?:state|specify|mention|provide|include|cover|disclose|contain)|"
    r"no\s+(?:information|mention|evidence|details?|record|clause)\s+(?:about|regarding|for|on|in)|"
    r"not\s+found\s+in\s+(?:this|the|these|selected)\s+(?:document|documents|sources?|files?)|"
    r"cannot\s+be\s+determined\s+from|"
    r"insufficient\s+(?:evidence|information)"
    r")\b",
    re.IGNORECASE,
)

_CONFLICT_ACK_RE = re.compile(
    r"\b(?:contradict|conflict|disagree|discrepancy|differ(?:s|ing)?|inconsistent|"
    r"whereas|however|on\s+the\s+other\s+hand|instead\s+of|vary|varies)\b",
    re.IGNORECASE,
)


@dataclass
class ComponentAssessment:
    """Explicit evidence outcome for one decomposed question component."""

    id: str
    question: str
    kind: str
    evidence_required: str
    status: ComponentStatus
    answered: bool
    reason: str = ""
    depends_on: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    target_documents: list[str] = field(default_factory=list)
    citations: list[int] = field(default_factory=list)
    pages: list[int] = field(default_factory=list)
    claims: list[str] = field(default_factory=list)
    contradiction_detected: bool = False
    best_vector_score: float = 0.0
    best_rerank_score: float | None = None

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class CoverageReport:
    """Whole-answer coverage evaluation across all requested components."""

    answer_status: AnswerStatus
    fully_grounded: bool
    addressed_count: int
    supported_count: int
    total_count: int
    components: list[ComponentAssessment]
    grounding: dict[str, int]
    claims: list[dict]
    contradictions: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "answer_status": self.answer_status,
            "fully_grounded": self.fully_grounded,
            "addressed_count": self.addressed_count,
            "supported_count": self.supported_count,
            "total_count": self.total_count,
            "components": [c.as_dict() for c in self.components],
            "contradictions": list(self.contradictions),
        }


def is_abstention_sentence(text: str) -> bool:
    """True when a sentence explicitly reports missing source evidence rather than making a claim."""
    cleaned = MARKER_RE.sub("", text).strip()
    return bool(cleaned and _ABSTAIN_SENTENCE_RE.search(cleaned))


def _stemmed_tokens(text: str) -> set[str]:
    return {_stem(t) for t in _content_tokens(MARKER_RE.sub(" ", text))}


def _map_sentence_to_components(
    sentence: str,
    markers: list[int],
    components: list[QuestionComponent],
    chunks_by_marker: dict[int, Retrieved],
) -> list[str]:
    """Match a sentence in the generated answer back to the question component(s) it addresses."""
    if len(components) == 1:
        return [components[0].id]

    explicit = re.findall(r"\b(c\d+)\b", sentence, re.IGNORECASE)
    valid_ids = {c.id.lower(): c.id for c in components}
    matched_explicit = [valid_ids[e.lower()] for e in explicit if e.lower() in valid_ids]
    if matched_explicit:
        return list(dict.fromkeys(matched_explicit))

    sent_tokens = _stemmed_tokens(sentence)
    scores: dict[str, float] = {c.id: 0.0 for c in components}

    # Chunk provenance: weight components whose retrieved chunks the sentence actually cites.
    for m in markers:
        ch = chunks_by_marker.get(m)
        if ch is None:
            continue
        for cid in ch.component_ids:
            if cid in scores:
                scores[cid] += 1.2

    # Direct lexical/stemmed alignment against component question and constraints.
    for comp in components:
        comp_tokens = _stemmed_tokens(f"{comp.question} {comp.source_span} {' '.join(comp.constraints)}")
        if comp_tokens and sent_tokens:
            overlap = len(comp_tokens & sent_tokens)
            scores[comp.id] += 2.0 * (overlap / max(len(comp_tokens), 1)) + 0.5 * overlap
        # Boost document name mentions when user queried multiple named docs.
        low = sentence.lower()
        for doc_hint in comp.target_documents:
            stem = doc_hint.rsplit(".", 1)[0].lower()
            if doc_hint.lower() in low or (stem and stem in low):
                scores[comp.id] += 1.5

    ranked = sorted(scores.items(), key=lambda item: -item[1])
    if not ranked or ranked[0][1] <= 0.15:
        return []

    best_score = ranked[0][1]
    selected = [ranked[0][0]]
    # Allow one sentence ("Term is 24 months [1] and cap is $2M [2]") to address multiple close components.
    for cid, sc in ranked[1:]:
        if sc >= max(1.4, best_score * 0.7):
            selected.append(cid)
    return selected


def build_component_prompt_instructions(
    decomposition: QuestionDecomposition,
    bundle: RetrievalBundle,
    chunks: list[Retrieved],
) -> str:
    """Format explicit component coverage & contradiction cues for generation."""
    if not decomposition.components:
        return ""
    marker_by_chunk_id = {c.id: idx for idx, c in enumerate(chunks, start=1)}
    comp_res_map = {r.component_id: r for r in bundle.components}

    lines: list[str] = []
    if decomposition.is_multi_part:
        lines.append("QUESTION COMPONENTS (address EVERY part explicitly in order):")
        for comp in decomposition.components:
            res = comp_res_map.get(comp.id)
            if res and res.failed:
                lines.append(
                    f"- [{comp.id}] {comp.question} -> RETRIEVAL FAILED: explain that sources for this part could not be retrieved."
                )
            elif res and res.abstained:
                lines.append(
                    f"- [{comp.id}] {comp.question} -> NO RELEVANT EVIDENCE FOUND: state plainly that the sources do not state this; do NOT guess."
                )
            else:
                marker_nums = [
                    marker_by_chunk_id[cid]
                    for cid in (res.chunk_ids if res else [])
                    if cid in marker_by_chunk_id
                ]
                m_str = ", ".join(f"[{n}]" for n in marker_nums[:5]) or "SOURCES"
                lines.append(
                    f"- [{comp.id}] {comp.question} -> USE EVIDENCE IN {m_str}; cite marker(s) or state plainly if not answered."
                )
    if bundle.contradictions:
        lines.append("")
        lines.append("POTENTIAL CONTRADICTIONS IN SOURCES:")
        for conflict in bundle.contradictions[:3]:
            lines.append(
                f"- {conflict['doc_a']} (P.{conflict['page_a']}) vs {conflict['doc_b']} (P.{conflict['page_b']}): {conflict['reason']}. Report both conflicting positions instead of picking only one."
            )
    return "\n".join(lines)


def evaluate_coverage(
    *,
    decomposition: QuestionDecomposition,
    bundle: RetrievalBundle,
    chunks: list[Retrieved],
    answer: str,
    checks: list[ClaimCheck],
    abstained_whole: bool = False,
) -> CoverageReport:
    """Assess evidence outcome for each component and compute overall answer status."""
    components = decomposition.components or []
    comp_res_map: dict[str, ComponentRetrievalResult] = {r.component_id: r for r in bundle.components}
    chunks_by_marker = {idx: chunk for idx, chunk in enumerate(chunks, start=1)}
    marker_by_chunk_id = {chunk.id: idx for idx, chunk in enumerate(chunks, start=1)}

    factual_by_comp: dict[str, list[ClaimCheck]] = {c.id: [] for c in components}
    abstain_sentences_by_comp: dict[str, list[ClaimCheck]] = {c.id: [] for c in components}
    effective_factual_checks: list[ClaimCheck] = []
    claim_rows: list[dict] = []

    answer_acks_conflict = bool(_CONFLICT_ACK_RE.search(answer))

    for check in checks:
        mapped_ids = _map_sentence_to_components(
            check.text, check.markers, components, chunks_by_marker
        )
        is_abstain_stmt = is_abstention_sentence(check.text)
        mapped_to_abstained = any(
            (comp_res_map.get(cid) is not None and comp_res_map[cid].abstained)
            for cid in mapped_ids
        )
        # Honest "not stated in sources" sentence for an unanswerable part (or with valid source context)
        # must not be flagged as a fabricated NO SOURCE hallucination, while still leaving that
        # component status = "not_answerable".
        if is_abstain_stmt and (
            (not check.markers and (mapped_to_abstained or decomposition.is_multi_part))
            or (check.markers and mapped_to_abstained and check.status == "unsupported")
        ):
            for cid in mapped_ids:
                abstain_sentences_by_comp[cid].append(check)
            claim_rows.append({
                "text": check.text,
                "supported": False,
                "status": "not_answerable",
                "markers": check.markers,
                "reason": "explicitly reported missing evidence for component",
                "verifier": "abstention",
                "component_ids": mapped_ids,
            })
            continue

        effective_factual_checks.append(check)
        for cid in mapped_ids:
            factual_by_comp[cid].append(check)
        claim_rows.append({
            "text": check.text,
            "supported": check.supported,
            "status": check.status,
            "markers": check.markers,
            "reason": check.reason,
            "verifier": check.source,
            "component_ids": mapped_ids,
        })

    # Recompute factual grounding summary (exact legacy keys for compatibility).
    grounding_counts = summarize(effective_factual_checks)

    assessments: list[ComponentAssessment] = []
    decomp_failed = decomposition.status == "failed"

    for comp in components:
        res = comp_res_map.get(comp.id)
        f_checks = factual_by_comp.get(comp.id, [])
        a_checks = abstain_sentences_by_comp.get(comp.id, [])
        has_conflict = bool((res and res.contradictions) or bundle.contradictions)

        cited_markers = sorted({m for ch in f_checks for m in ch.markers})
        if not cited_markers and res and res.chunk_ids and not res.abstained and (f_checks or not abstained_whole):
            cited_markers = [marker_by_chunk_id[cid] for cid in res.chunk_ids if cid in marker_by_chunk_id][:4]
        pages = sorted({
            pno
            for m in cited_markers
            if m in chunks_by_marker
            for pno in range(chunks_by_marker[m].page_start, chunks_by_marker[m].page_end + 1)
        })
        if not pages and res and res.candidate_pages:
            pages = list(res.candidate_pages[:4])

        # Determine component status from the 6 canonical outcomes.
        if decomp_failed:
            status: ComponentStatus = "failed"
            answered = bool(f_checks)
            reason = decomposition.error or "question decomposition failed"
        elif res is not None and res.failed:
            status = "failed"
            answered = False
            reason = res.error or "component retrieval failed"
        elif abstained_whole or (res is not None and res.abstained):
            # If retrieval abstained on this component, any fabricated factual claims about it are unsupported.
            bad_fab = [c for c in f_checks if c.status in {"unsupported", "partial", "error"}]
            if bad_fab:
                status = "unsupported"
                answered = True
                reason = "No retrieval evidence for this component; generated claim was unsupported"
            else:
                status = "not_answerable"
                answered = False
                reason = (res.abstain_reason if res and res.abstain_reason else "No relevant evidence in sources")
        elif any(c.status == "error" for c in f_checks):
            # A verifier timeout is infrastructure, not evidence. When other
            # claims in the same component were verified, keep their support and
            # report the unanswered remainder as partial; only a component with
            # no verified claim at all is verification_failed.
            err_check = next(c for c in f_checks if c.status == "error")
            verified = [c for c in f_checks if c.status in {"supported", "partial"}]
            if verified:
                status = "partial"
                answered = True
                reason = (
                    f"{len(verified)} claim(s) verified; "
                    f"{sum(1 for c in f_checks if c.status == 'error')} unverified: "
                    f"{err_check.reason or 'verification failed'}"
                )
            else:
                status = "verification_failed"
                answered = True
                reason = err_check.reason or "verification failed"
        elif a_checks and not f_checks:
            status = "not_answerable"
            answered = False
            reason = "Sources do not contain information to answer this component"
        elif not f_checks:
            status = "not_answerable"
            answered = False
            reason = "Component was not addressed in the response"
        elif all(c.status == "supported" for c in f_checks):
            if has_conflict and not answer_acks_conflict:
                status = "partial"
                answered = True
                reason = "Retrieved sources contain conflicting statements not distinguished in the answer"
            else:
                status = "supported"
                answered = True
                reason = "Answered and verified against cited sources"
        elif any(c.status in {"supported", "partial"} for c in f_checks):
            status = "partial"
            answered = True
            reason = "Only partly supported by cited sources"
        else:
            status = "unsupported"
            answered = True
            reason = next((c.reason for c in f_checks if c.reason), "Unsupported by cited sources")

        assessments.append(
            ComponentAssessment(
                id=comp.id,
                question=comp.question,
                kind=comp.kind,
                evidence_required=comp.evidence_required,
                status=status,
                answered=answered,
                reason=reason,
                depends_on=list(comp.depends_on),
                constraints=list(comp.constraints),
                target_documents=list(comp.target_documents),
                citations=cited_markers,
                pages=pages,
                claims=[c.text for c in f_checks],
                contradiction_detected=has_conflict,
                best_vector_score=res.best_vector_score if res else 0.0,
                best_rerank_score=res.best_rerank_score if res else None,
            )
        )

    total_count = len(assessments)
    supported_count = sum(1 for a in assessments if a.status == "supported")
    addressed_count = sum(1 for a in assessments if a.answered)

    # Whole-answer status: never fully_grounded unless EVERY requested component is supported
    # and zero factual claims are partial/unsupported/error.
    all_supported = (
        total_count > 0
        and supported_count == total_count
        and not decomp_failed
        and grounding_counts["partial"] == 0
        and grounding_counts["unsupported"] == 0
        and grounding_counts["error"] == 0
    )

    if total_count > 0 and all(a.status == "failed" for a in assessments):
        answer_status: AnswerStatus = "failed"
    elif total_count > 0 and all(a.status == "not_answerable" for a in assessments):
        answer_status = "not_answerable"
    elif total_count > 0 and all(a.status == "verification_failed" for a in assessments):
        answer_status = "verification_failed"
    elif all_supported:
        answer_status = "supported"
    elif any(a.status in {"supported", "partial"} for a in assessments) or grounding_counts["supported"] > 0:
        answer_status = "partial"
    elif any(a.status == "verification_failed" for a in assessments) or grounding_counts["error"] > 0:
        answer_status = "verification_failed"
    elif any(a.status == "failed" for a in assessments):
        answer_status = "failed"
    else:
        answer_status = "unsupported"

    return CoverageReport(
        answer_status=answer_status,
        fully_grounded=all_supported,
        addressed_count=addressed_count,
        supported_count=supported_count,
        total_count=total_count,
        components=assessments,
        grounding=grounding_counts,
        claims=claim_rows,
        contradictions=list(bundle.contradictions),
    )
