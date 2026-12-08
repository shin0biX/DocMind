"""Multi-part question decomposition for M6 (R-04b).

Splits compound, comparative, conditional, enumerated, and multi-document user
queries into structured, traceable sub-questions while leaving ordinary single-
part questions intact at zero LLM cost.
"""

from __future__ import annotations

import logging
import re
import time
from asyncio import wait_for
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Literal

from app.config import settings
from app.providers.llm.base import LLMProvider
from app.services.budget import compute_cost
from app.services.chunking import count_tokens
from app.services.model_config import active_fast_model
from app.services.retrieval import COMPREHENSIVE_RE, OVERVIEW_RE
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

ComponentKind = Literal["fact", "list", "comparison", "condition", "synthesis"]
ComplexityKind = Literal["single", "compound", "comparison", "conditional", "list", "multi_doc"]

# Fixed idiomatic pairings joined by "and"/"or" that represent one concept
# rather than two separate sub-questions.
_NON_SPLIT_PHRASES = (
    "terms and conditions",
    "rights and obligations",
    "representations and warranties",
    "indirect or consequential",
    "research and development",
    "privacy and confidentiality",
    "confidentiality and non-disclosure",
    "terms and provisions",
    "fees and expenses",
    "costs and expenses",
    "time and materials",
    "force majeure",
    "pros and cons",
    "cause and effect",
    "name and role",
    "date and time",
)

# Interrogative / imperative sentence starters so declarative framing sentences
# ("I am reviewing the vendor contract. What is the notice period?") are not
# turned into independent sub-questions.
_REQUEST_START_RE = re.compile(
    r"^\s*(?:please\s+|can you\s+|could you\s+|would you\s+|tell me\s+)?"
    r"(?:what|which|who|whom|whose|when|where|why|how|is|are|was|were|do|does|did|"
    r"can|could|would|should|has|have|had|list|give|show|explain|describe|"
    r"compare|contrast|summarize|summarise|extract|identify|check|verify|"
    r"find|state|specify|determine|if|whether|in|on|under|regarding)\b",
    re.IGNORECASE,
)

_COMPARE_RE = re.compile(
    r"\b(?:compare|contrast|difference(?:s)?\s+between|how\s+does\b.+\bdiffer\s+from|"
    r"versus|vs\.?|side\s+by\s+side)\b",
    re.IGNORECASE,
)
_BETWEEN_PAIR_RE = re.compile(
    r"\b(?:compare|contrast|differences?\s+between)\s+(.+?)\s+(?:between|across|in)\s+(.+?)\s+(?:and|vs\.?|versus)\s+(.+?)[?.\s]*$",
    re.IGNORECASE,
)
_COMPARE_PAIR_RE = re.compile(
    r"\b(?:compare|contrast|differences?\s+between)\s+(.+?)\s+(?:and|vs\.?|versus|with|against)\s+(.+?)[?.\s]*$",
    re.IGNORECASE,
)
_CONJUNCTION_QUESTION_RE = re.compile(
    r"\s*(?:;\s*|\s*,\s+(?=(?:who|what|which|when|where|why|how|whether|does|do|did|is|are|can|could|may|might|must|should|will|would)\b)|"
    r"\s+(?:and\s+also|and\s+then|and|plus|as\s+well\s+as|along\s+with)\s+"
    r"(?=(?:what|which|who|when|where|why|how|is|are|does|do|did|can|could|may|might|must|should|"
    r"will|would|whether|list|explain|describe|compare|state|identify|check|in\s+|for\s+|the\s+[a-z]))"
    r"|\s+also\s+(?=(?:what|which|who|when|where|why|how|is|are|does|do|did|can|may|"
    r"list|explain|state|check)))\s*",
    re.IGNORECASE,
)
_IF_SO_RE = re.compile(
    r"^(.+?)[,;?\s]+\band\s+if\s+(?:so|not|yes|no|applicable|present|it\s+does|it\s+is|there\s+is)\b[,:\s]*(.+)$",
    re.IGNORECASE,
)
_LEADING_CONDITION_RE = re.compile(
    r"^\s*((?:if|when|assuming|provided\s+that|in\s+the\s+event\s+that|unless)\b[^,?]+),\s*(.+)$",
    re.IGNORECASE,
)
_BULLET_SPLIT_RE = re.compile(r"(?:^|\n)\s*(?:\d+[.)]|[a-zA-Z][.)]|[-*•])\s+")
_VERSUS_CLAUSE_RE = re.compile(
    r"^(.+?)\b(?:versus|vs\.?)\s+(.+)$",
    re.IGNORECASE,
)
_MULTI_ATTR_RE = re.compile(
    r"^\s*(?:(?:can|could|would)\s+you\s+)?(?:please\s+)?"
    r"(?:(?:what|which)\s+(?:is|are|was|were)\s+(?:the\s+)?|"
    r"(?:does|do)\s+(?:the|this)\s+[a-z0-9_.\-]+\s+(?:specify|state|cover|include|contain|mention|list)\s+(?:the\s+)?|"
    r"(?:tell\s+me|give\s+me|list|identify|provide|state|find|show|extract)\s+(?:the\s+)?)"
    r"(.+?)[?.\s]*$",
    re.IGNORECASE,
)
_CONTEXT_PREFIX_RE = re.compile(
    r"^\s*((?:across|according\s+to|in|under|for|on|regarding|based\s+on)\s+.+?)\s*[,:]\s+"
    r"(?=(?:what|which|who|whom|whose|when|where|why|how|is|are|does|do|did|can|could|may|should|will|would|whether|list|explain|compare)\b)(.+)$",
    re.IGNORECASE,
)

_DECOMPOSE_SYSTEM = (
    "You break down a user question for a document QA system into distinct, answerable "
    "sub-questions when — and ONLY when — the question asks for multiple independent facts, "
    "enumerated dimensions, comparisons across entities/documents, or coupled conditional follow-ups.\n"
    "Rules:\n"
    "1. Do NOT decompose ordinary single-part questions. Keep simple lookups, single concepts, "
    "and single-topic lists together as 1 component with is_multi_part=false.\n"
    "2. Do NOT turn declarative context/preamble sentences ('We are reviewing X.') into sub-questions.\n"
    "3. Keep idiomatic compound nouns intact ('terms and conditions', 'between A and B agreement').\n"
    "4. Preserve shared constraints, dates, conditions, entities, and document names inside every "
    "component question so each component retrieves evidence accurately on its own.\n"
    "5. For comparisons ('Compare X between A and B'), emit one component per compared entity/document "
    "or dimension with kind='comparison' so missing evidence for either side is visible.\n"
    "6. For coupled conditions ('Does X exist, and if so what is Y?'), set depends_on=['c1'] on c2.\n"
    "7. Emit at most MAX_COMPONENTS components, ordered logically from c1..cN.\n"
    "Reply with JSON only matching the schema."
)


class _ComponentRaw(BaseModel):
    question: str
    kind: ComponentKind = "fact"
    evidence_required: str = ""
    depends_on: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    target_documents: list[str] = Field(default_factory=list)
    source_span: str = ""


class _DecomposeRaw(BaseModel):
    is_multi_part: bool = False
    complexity: ComplexityKind = "single"
    relationship: str = "single_intent"
    components: list[_ComponentRaw] = Field(default_factory=list)


@dataclass
class QuestionComponent:
    """One distinct answerable requirement extracted from a user question."""

    id: str
    question: str
    kind: ComponentKind = "fact"
    evidence_required: str = ""
    depends_on: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    target_documents: list[str] = field(default_factory=list)
    source_span: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class QuestionDecomposition:
    """Structured plan tracing decomposed sub-questions back to the original question."""

    original_question: str
    is_multi_part: bool
    complexity: ComplexityKind
    relationship: str
    components: list[QuestionComponent]
    mode: Literal["heuristic", "model", "fallback"] = "heuristic"
    status: Literal["ok", "failed"] = "ok"
    error: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: int = 0
    cost_usd: float | None = None

    def as_dict(self) -> dict:
        return {
            "original_question": self.original_question,
            "is_multi_part": self.is_multi_part,
            "complexity": self.complexity,
            "relationship": self.relationship,
            "mode": self.mode,
            "status": self.status,
            "error": self.error,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "latency_ms": self.latency_ms,
            "cost_usd": self.cost_usd,
            "components": [c.as_dict() for c in self.components],
        }


def _clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _ensure_question_mark(text: str) -> str:
    cleaned = _clean_whitespace(text).rstrip(" ;,")
    if not cleaned:
        return cleaned
    if cleaned.endswith(("?", ".")):
        return cleaned
    return f"{cleaned}?" if _REQUEST_START_RE.match(cleaned) else f"{cleaned}."


def _default_evidence_required(sub_q: str, kind: ComponentKind) -> str:
    core = _clean_whitespace(sub_q).rstrip("?.!")
    if kind == "comparison":
        return f"Direct figures, dates, or terms needed to answer: {core}"
    if kind == "condition":
        return f"Conditional clause, trigger, or exception supporting: {core}"
    if kind == "list":
        return f"Enumerated entries or items in the sources for: {core}"
    if kind == "synthesis":
        return f"Representative passages across relevant documents addressing: {core}"
    return f"Explicit statement or figure in the sources answering: {core}"


def _extract_doc_hints(text: str, document_names: Sequence[str]) -> list[str]:
    """Files a question names explicitly; never inferred from loose keyword overlap.

    The earlier rule matched a file when all words of its stem appeared anywhere
    in the question. "Which audit firm signed the FY2026 financial statements"
    therefore matched ``Financial_Statements_FY2026.xlsx`` (on "financial",
    "statements", "fy2026") and pinned retrieval to a workbook that cannot hold
    the auditor's name. Only a literal file/stem/phrase reference narrows scope.
    """
    if not document_names:
        return []
    low = " ".join(text.lower().split())
    hits: list[str] = []
    for name in document_names:
        name_low = name.lower()
        stem = name.rsplit(".", 1)[0].lower()
        stem_words = re.sub(r"[_\-.]+", " ", stem).strip()
        if name_low in low:
            hits.append(name)
            continue
        if len(stem) >= 4 and re.search(rf"\b{re.escape(stem)}\b", low):
            hits.append(name)
            continue
        if len(stem_words) >= 4 and re.search(rf"\b{re.escape(stem_words)}\b", low):
            hits.append(name)
    return hits


def _mask_non_split_phrases(text: str) -> tuple[str, dict[str, str]]:
    masked = text
    replacements: dict[str, str] = {}
    for idx, phrase in enumerate(_NON_SPLIT_PHRASES):
        pattern = re.compile(rf"\b{re.escape(phrase)}\b", re.IGNORECASE)
        match = pattern.search(masked)
        if match:
            token = f"__PHRASE_{idx}__"
            replacements[token] = match.group(0)
            masked = pattern.sub(token, masked)
    # Also protect "between X and Y" (including multi-word entity names) when not comparing two sources/entities.
    if not _COMPARE_RE.search(masked):
        between_pat = re.compile(
            r"\bbetween\s+[A-Za-z0-9_.'-]+(?:\s+[A-Za-z0-9_.'-]+){0,4}\s+and\s+[A-Za-z0-9_.'-]+(?:\s+[A-Za-z0-9_.'-]+){0,4}\b",
            re.IGNORECASE,
        )
        for idx, match in enumerate(list(between_pat.finditer(masked))):
            token = f"__BETWEEN_{idx}__"
            replacements[token] = match.group(0)
            masked = masked.replace(match.group(0), token, 1)
    return masked, replacements


def _unmask(text: str, replacements: dict[str, str]) -> str:
    out = text
    for token, original in replacements.items():
        out = out.replace(token, original)
    return out


def _strip_preamble_sentences(question: str) -> tuple[str, list[str]]:
    """Separate non-request framing sentences from the actual question(s)."""
    cleaned = _clean_whitespace(question)
    abbr_pat = re.compile(
        r"\b(?:Inc|Ltd|Corp|Co|No|Mr|Ms|Dr|St|vs|e\.g|i\.e|v\d+(?:\.\d+)?)\.(?=\s+(?:[a-z0-9]|and\b|or\b|of\b|for\b|in\b))"
    )
    protected = abbr_pat.sub(lambda m: m.group(0)[:-1] + "<DOT>", cleaned)
    parts = [p.replace("<DOT>", ".").strip() for p in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", protected) if p.strip()]
    if len(parts) <= 1:
        return cleaned, []
    requests: list[str] = []
    preambles: list[str] = []
    for part in parts:
        is_question = part.endswith("?")
        starts_as_request = bool(_REQUEST_START_RE.match(part)) and not part.lower().startswith(
            ("we ", "i ", "our ", "my ", "there ", "here ")
        )
        if is_question or starts_as_request:
            requests.append(part)
        else:
            preambles.append(part)
    if not requests:
        return cleaned, []
    if len(requests) == 1 and preambles:
        return requests[0], preambles
    return " ".join(requests), preambles


def _heuristic_decompose(
    question: str,
    document_names: Sequence[str] = (),
    *,
    max_components: int = 5,
) -> QuestionDecomposition:
    cleaned = _clean_whitespace(question)
    if not cleaned:
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=False,
            complexity="single",
            relationship="single_intent",
            components=[],
            mode="heuristic",
        )

    is_generic_overview = (
        not _BETWEEN_PAIR_RE.search(cleaned)
        and not _COMPARE_RE.search(cleaned)
        and (
            COMPREHENSIVE_RE.search(cleaned)
            or (OVERVIEW_RE.search(cleaned) and "?" not in cleaned[:-1] and not re.search(r"\bexecutive\s+summary\b", cleaned, re.IGNORECASE))
        )
    )
    if is_generic_overview:
        hints = _extract_doc_hints(cleaned, document_names)
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=False,
            complexity="multi_doc" if len(document_names) > 1 or len(hints) > 1 else "single",
            relationship="document_overview",
            components=[
                QuestionComponent(
                    id="c1",
                    question=cleaned,
                    kind="synthesis",
                    evidence_required=_default_evidence_required(cleaned, "synthesis"),
                    target_documents=hints,
                    source_span=cleaned,
                )
            ],
            mode="heuristic",
        )

    active_text, preambles = _strip_preamble_sentences(cleaned)
    shared_constraints: list[str] = []
    working = active_text

    cond_match = _LEADING_CONDITION_RE.match(working)
    if cond_match:
        condition_clause = _clean_whitespace(cond_match.group(1))
        shared_constraints.append(condition_clause)
        working_body = _clean_whitespace(cond_match.group(2))
    else:
        ctx_match = _CONTEXT_PREFIX_RE.match(working)
        if ctx_match:
            candidate_ctx = _clean_whitespace(ctx_match.group(1))
            doc_only_prefix = bool(_extract_doc_hints(candidate_ctx, document_names)) and bool(
                re.match(r"^(?:across|between|in|from|using|for)\b", candidate_ctx, re.IGNORECASE)
            )
            shared_constraints.append(candidate_ctx)
            condition_clause = "" if doc_only_prefix else candidate_ctx
            working_body = _clean_whitespace(ctx_match.group(2))
        else:
            condition_clause = ""
            working_body = working

    masked, replacements = _mask_non_split_phrases(working_body)

    # 1. Explicit "X, and if so / if not what is Y?" conditional chain.
    if_so = _IF_SO_RE.match(masked)
    if if_so:
        first_q = _ensure_question_mark(_unmask(if_so.group(1), replacements))
        second_raw = _unmask(if_so.group(2), replacements)
        c1_cond = first_q.rstrip("?")
        neg_cond = bool(re.search(r"\band\s+if\s+not\b", masked, re.IGNORECASE))
        cond_prefix = (
            f"If not ({c1_cond})" if neg_cond else f"If {c1_cond[0].lower() + c1_cond[1:] if c1_cond else 'true'}"
        )
        if condition_clause and condition_clause.lower() not in first_q.lower():
            first_q = f"{condition_clause}, {first_q[0].lower() + first_q[1:]}" if len(first_q) > 1 else first_q
        second_q = _ensure_question_mark(f"{cond_prefix}, {second_raw}")
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=True,
            complexity="conditional",
            relationship="conditional_followup:c2->c1",
            components=[
                QuestionComponent(
                    id="c1",
                    question=first_q,
                    kind="condition",
                    evidence_required=_default_evidence_required(first_q, "condition"),
                    constraints=list(shared_constraints),
                    target_documents=_extract_doc_hints(first_q, document_names),
                    source_span=_unmask(if_so.group(1), replacements).strip(),
                ),
                QuestionComponent(
                    id="c2",
                    question=second_q,
                    kind="fact",
                    evidence_required=_default_evidence_required(second_q, "fact"),
                    depends_on=["c1"],
                    constraints=list(shared_constraints) + [f"conditioned on: {c1_cond}"],
                    target_documents=_extract_doc_hints(second_q, document_names) or _extract_doc_hints(first_q, document_names),
                    source_span=second_raw.strip(),
                ),
            ],
            mode="heuristic",
        )

    # 2. Explicit comparison ("Compare <dimension> between A and B" or "<cond1> versus <cond2>").
    if _COMPARE_RE.search(masked) or _CONJUNCTION_QUESTION_RE.search(masked):
        top_clauses = [c.strip() for c in _CONJUNCTION_QUESTION_RE.split(masked) if c.strip()]
        if len(top_clauses) > 1 and _BETWEEN_PAIR_RE.search(top_clauses[0]):
            sub_comps: list[QuestionComponent] = []
            for cl in top_clauses:
                sub = _heuristic_decompose(
                    _unmask(cl, replacements), document_names, max_components=max_components
                )
                for c in sub.components:
                    if len(sub_comps) >= max_components:
                        break
                    c.id = f"c{len(sub_comps) + 1}"
                    sub_comps.append(c)
            if len(sub_comps) > 1:
                return QuestionDecomposition(
                    original_question=question,
                    is_multi_part=True,
                    complexity="comparison",
                    relationship="comparison_and_followup",
                    components=sub_comps,
                    mode="heuristic",
                )

    if _COMPARE_RE.search(masked) or (condition_clause and _VERSUS_CLAUSE_RE.search(condition_clause)):
        between_match = _BETWEEN_PAIR_RE.search(masked)
        pair_match = between_match or _COMPARE_PAIR_RE.search(masked)
        if between_match:
            dimension = _clean_whitespace(_unmask(between_match.group(1), replacements))
            left = _clean_whitespace(_unmask(between_match.group(2), replacements))
            right = _clean_whitespace(_unmask(between_match.group(3), replacements))
            comps: list[QuestionComponent] = []
            for idx, subj in enumerate((left, right), start=1):
                if idx > max_components:
                    break
                q_txt = _ensure_question_mark(f"What is {dimension} for {subj}")
                comps.append(
                    QuestionComponent(
                        id=f"c{idx}",
                        question=q_txt,
                        kind="comparison",
                        evidence_required=_default_evidence_required(q_txt, "comparison"),
                        depends_on=["c1"] if idx == 2 else [],
                        constraints=list(shared_constraints) + [f"comparison subject: {subj}"],
                        target_documents=_extract_doc_hints(subj, document_names),
                        source_span=f"{dimension} ({subj})",
                    )
                )
            return QuestionDecomposition(
                original_question=question,
                is_multi_part=len(comps) > 1,
                complexity="comparison",
                relationship=f"comparison:{dimension}",
                components=comps,
                mode="heuristic",
            )
        if condition_clause and _VERSUS_CLAUSE_RE.search(condition_clause):
            vm = _VERSUS_CLAUSE_RE.search(condition_clause)
            assert vm is not None
            left_c = _clean_whitespace(_unmask(vm.group(1), replacements))
            right_c = _clean_whitespace(_unmask(vm.group(2), replacements))
            q1 = _ensure_question_mark(f"{left_c}, {working_body}")
            q2 = _ensure_question_mark(f"If {right_c}, {working_body}")
            return QuestionDecomposition(
                original_question=question,
                is_multi_part=True,
                complexity="conditional",
                relationship=f"conditional_comparison:{left_c} vs {right_c}",
                components=[
                    QuestionComponent(
                        id="c1", question=q1, kind="condition",
                        evidence_required=_default_evidence_required(q1, "condition"),
                        constraints=[left_c], target_documents=_extract_doc_hints(q1, document_names),
                        source_span=left_c,
                    ),
                    QuestionComponent(
                        id="c2", question=q2, kind="condition",
                        evidence_required=_default_evidence_required(q2, "condition"),
                        depends_on=["c1"], constraints=[right_c],
                        target_documents=_extract_doc_hints(q2, document_names),
                        source_span=right_c,
                    ),
                ],
                mode="heuristic",
            )
        versus_tail = re.search(r"^(.+?)\s+(?:according\s+to|in|under|for)\s+(.+?)\s+(?:versus|vs\.?)\s+(.+?)[?.\s]*$", masked, re.IGNORECASE)
        if versus_tail:
            stem = _clean_whitespace(_unmask(versus_tail.group(1), replacements))
            left_s = _clean_whitespace(_unmask(versus_tail.group(2), replacements))
            right_s = _clean_whitespace(_unmask(versus_tail.group(3), replacements))
            q1 = _ensure_question_mark(f"{stem} according to {left_s}")
            q2 = _ensure_question_mark(f"{stem} according to {right_s}")
            return QuestionDecomposition(
                original_question=question,
                is_multi_part=True,
                complexity="comparison",
                relationship=f"comparison:{left_s} vs {right_s}",
                components=[
                    QuestionComponent(
                        id="c1", question=q1, kind="comparison",
                        evidence_required=_default_evidence_required(q1, "comparison"),
                        constraints=list(shared_constraints),
                        target_documents=_extract_doc_hints(left_s, document_names),
                        source_span=left_s,
                    ),
                    QuestionComponent(
                        id="c2", question=q2, kind="comparison",
                        evidence_required=_default_evidence_required(q2, "comparison"),
                        depends_on=["c1"], constraints=list(shared_constraints),
                        target_documents=_extract_doc_hints(right_s, document_names),
                        source_span=right_s,
                    ),
                ],
                mode="heuristic",
            )
        if pair_match and not _MULTI_ATTR_RE.match(masked):
            left = _clean_whitespace(_unmask(pair_match.group(1), replacements))
            right = _clean_whitespace(_unmask(pair_match.group(2), replacements))
            if left and right and len(left.split()) <= 10 and len(right.split()) <= 10:
                q1 = _ensure_question_mark(f"What does the evidence state about {left}")
                q2 = _ensure_question_mark(f"What does the evidence state about {right}")
                return QuestionDecomposition(
                    original_question=question,
                    is_multi_part=True,
                    complexity="comparison",
                    relationship=f"comparison:{left} vs {right}",
                    components=[
                        QuestionComponent(
                            id="c1",
                            question=q1,
                            kind="comparison",
                            evidence_required=_default_evidence_required(q1, "comparison"),
                            constraints=list(shared_constraints),
                            target_documents=_extract_doc_hints(left, document_names),
                            source_span=left,
                        ),
                        QuestionComponent(
                            id="c2",
                            question=q2,
                            kind="comparison",
                            evidence_required=_default_evidence_required(q2, "comparison"),
                            depends_on=["c1"],
                            constraints=list(shared_constraints),
                            target_documents=_extract_doc_hints(right, document_names),
                            source_span=right,
                        ),
                    ],
                    mode="heuristic",
                )

    raw_parts: list[str] = []

    # 3. Bullet / numbered lists in the prompt.
    if _BULLET_SPLIT_RE.search(masked):
        raw_parts = [p.strip() for p in _BULLET_SPLIT_RE.split(masked) if p.strip()]

    # 4. Multiple sentence-level requests ("What is A? Also what is B?").
    if len(raw_parts) <= 1:
        sent_parts = [p.strip() for p in re.split(r"(?<=[?])\s+|\s*;\s*", masked) if p.strip()]
        if len(sent_parts) > 1:
            raw_parts = sent_parts

    # 5. Coordinated attributes under one question stem ("What are A, B, and C?")
    complexity: ComplexityKind = "compound"
    if len(raw_parts) <= 1:
        attr_match = _MULTI_ATTR_RE.match(masked)
        if attr_match:
            inner = attr_match.group(1).strip()
            trail_match = re.search(r"\s+((?:in|on|from|under|of)\s+[A-Za-z0-9_.\- ]{2,35})$", inner, re.IGNORECASE)
            trail = ""
            if trail_match and "," in inner[: trail_match.start()]:
                trail = f" {trail_match.group(1).strip()}"
                inner = inner[: trail_match.start()].strip()
            items = [
                re.sub(r"^(?:the|and|or)\s+", "", p.strip(" ,"), flags=re.IGNORECASE).strip()
                for p in re.split(r"\s*,\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+", inner)
                if p.strip(" ,")
            ]
            if (
                2 <= len(items) <= max_components
                and all(len(it.split()) <= 8 for it in items)
                and (len(items) >= 3 or all(len(it) >= 4 for it in items))
            ):
                raw_parts = [
                    (f"What is the {it}{trail}?" if not _REQUEST_START_RE.match(it) else f"{it}{trail}")
                    for it in items
                ]
                complexity = "list" if len(items) >= 3 else "compound"

    # 6. Coordinated question clauses ("What is A, who owns B, and when is C?").
    if len(raw_parts) <= 1:
        conj_parts = [p.strip() for p in _CONJUNCTION_QUESTION_RE.split(masked) if p.strip()]
        if len(conj_parts) > 1:
            raw_parts = conj_parts

    if len(raw_parts) <= 1:
        hints = _extract_doc_hints(cleaned, document_names)
        if preambles and active_text:
            comp_q = active_text
            comp_constraints = [
                p for p in preambles
                if re.search(r"\b(?:20\d\d|under|only|for|clause|section)\b", p, re.IGNORECASE)
            ]
        else:
            comp_q = cleaned
            comp_constraints = list(shared_constraints)
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=False,
            complexity="multi_doc" if len(hints) > 1 else "single",
            relationship="single_intent",
            components=[
                QuestionComponent(
                    id="c1",
                    question=_ensure_question_mark(comp_q),
                    kind="fact",
                    evidence_required=_default_evidence_required(comp_q, "fact"),
                    constraints=comp_constraints,
                    target_documents=hints,
                    source_span=comp_q,
                )
            ],
            mode="heuristic",
        )

    components: list[QuestionComponent] = []
    seen_norm: set[str] = set()
    for part in raw_parts:
        unmasked = _clean_whitespace(_unmask(part, replacements))
        unmasked = re.sub(r"^(?:and|also|plus|furthermore|additionally)\s+", "", unmasked, flags=re.IGNORECASE).strip()
        if not unmasked:
            continue
        if condition_clause and condition_clause.lower() not in unmasked.lower():
            q_body = unmasked[0].lower() + unmasked[1:] if len(unmasked) > 1 and not unmasked[:2].isupper() else unmasked
            full_q = _ensure_question_mark(f"{condition_clause}, {q_body}")
        else:
            full_q = _ensure_question_mark(unmasked)
        key = re.sub(r"[^a-z0-9]+", " ", full_q.lower()).strip()
        if not key or key in seen_norm:
            continue
        seen_norm.add(key)
        idx = len(components) + 1
        if idx > max_components:
            break
        kind: ComponentKind = "condition" if condition_clause else ("list" if complexity == "list" else "fact")
        hints = _extract_doc_hints(unmasked, document_names) or _extract_doc_hints(
            " ".join(shared_constraints), document_names
        )
        components.append(
            QuestionComponent(
                id=f"c{idx}",
                question=full_q,
                kind=kind,
                evidence_required=_default_evidence_required(full_q, kind),
                depends_on=[],
                constraints=list(shared_constraints),
                target_documents=hints,
                source_span=unmasked,
            )
        )

    if len(components) <= 1:
        single_q = components[0].question if components else _ensure_question_mark(cleaned)
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=False,
            complexity="single",
            relationship="single_intent",
            components=[
                QuestionComponent(
                    id="c1",
                    question=single_q,
                    kind="fact",
                    evidence_required=_default_evidence_required(single_q, "fact"),
                    constraints=list(shared_constraints),
                    target_documents=_extract_doc_hints(cleaned, document_names),
                    source_span=cleaned,
                )
            ],
            mode="heuristic",
        )

    if any(c.target_documents for c in components) and len(document_names) > 1:
        complexity = "multi_doc"
    elif condition_clause:
        complexity = "conditional"

    return QuestionDecomposition(
        original_question=question,
        is_multi_part=True,
        complexity=complexity,
        relationship=(
            f"conditional:{condition_clause}" if condition_clause else (
                "enumerated_list" if complexity == "list" else "independent_parts"
            )
        ),
        components=components,
        mode="heuristic",
    )


def needs_decomposition_check(question: str, document_names: Sequence[str] = ()) -> bool:
    """Fast pre-gate avoiding LLM calls on ordinary single-part queries."""
    cleaned = _clean_whitespace(question)
    if not cleaned:
        return False
    if COMPREHENSIVE_RE.search(cleaned):
        return False
    if _COMPARE_RE.search(cleaned):
        return True
    if _BULLET_SPLIT_RE.search(cleaned):
        return True
    if cleaned.count("?") >= 2 or ";" in cleaned:
        return True
    if _IF_SO_RE.search(cleaned):
        return True
    # Coordinated distinct requests or multi-attribute lists.
    heuristic = _heuristic_decompose(cleaned, document_names)
    if heuristic.is_multi_part:
        return True
    return bool(
        len(_extract_doc_hints(cleaned, document_names)) >= 2
        and re.search(r"\band\b|\bvs\.?\b|\bcompare\b", cleaned, re.IGNORECASE)
    )


async def decompose_question(
    question: str,
    *,
    document_names: Sequence[str] = (),
    provider: LLMProvider | None = None,
) -> QuestionDecomposition:
    """Decompose ``question`` into structured sub-questions with bounded calls and explicit failure."""
    cleaned = _clean_whitespace(question)
    max_components = max(1, settings.decompose_max_components)
    heuristic = _heuristic_decompose(cleaned, document_names, max_components=max_components)

    if (
        not settings.decompose_enabled
        or settings.decompose_mode == "heuristic"
        or not needs_decomposition_check(cleaned, document_names)
    ):
        return heuristic

    # In auto mode, skip slow LLM round-trips when deterministic structural rules
    # already cleanly split the sub-questions (while still escalating subtle or
    # unsplit multi-doc/conditional ambiguities to the fast model).
    if settings.decompose_mode == "auto" and heuristic.is_multi_part:
        return heuristic

    if provider is None:
        if settings.llm_provider == "fake":
            return heuristic
        from app.providers.llm import get_fast_llm_provider

        provider = get_fast_llm_provider()

    if provider.name.startswith("fake"):
        return heuristic

    started = time.monotonic()
    schema_hint = (
        '{"is_multi_part":bool,"complexity":"single|compound|comparison|conditional|list|multi_doc",'
        '"relationship":str,"components":[{"question":str,"kind":"fact|list|comparison|condition|synthesis",'
        '"evidence_required":str,"depends_on":[str],"constraints":[str],"target_documents":[str],"source_span":str}]}'
    )
    sys_msg = _DECOMPOSE_SYSTEM.replace("MAX_COMPONENTS", str(max_components))
    user_payload = (
        f"Available documents: {list(document_names) if document_names else ['(single document)']}\n"
        f"Question: {cleaned}\n\n"
        f"Schema: {schema_hint}"
    )
    messages = [
        {"role": "system", "content": sys_msg},
        {"role": "user", "content": user_payload},
    ]
    prompt_tokens = sum(count_tokens(m["content"]) for m in messages)
    model_name = getattr(provider, "active_model", active_fast_model())
    timeout = min(float(settings.llm_timeout_seconds), float(settings.decompose_timeout_seconds))

    try:
        raw = await wait_for(
            provider.complete_json(messages, schema={"type": "object"}, temperature=0),
            timeout,
        )
        parsed = _DecomposeRaw.model_validate(raw)
    except TimeoutError:
        reason = f"question decomposition timed out after {timeout:.0f}s"
        logger.warning("decompose.timeout latency_ms=%d", int((time.monotonic() - started) * 1000))
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=heuristic.is_multi_part,
            complexity=heuristic.complexity,
            relationship=heuristic.relationship,
            components=heuristic.components,
            mode="fallback",
            status="failed",
            error=reason,
            prompt_tokens=prompt_tokens,
            latency_ms=int((time.monotonic() - started) * 1000),
            cost_usd=compute_cost(model_name, prompt_tokens, 0),
        )
    except Exception as exc:
        reason = f"question decomposition failed ({type(exc).__name__})"
        logger.warning("decompose.failed error=%s", type(exc).__name__)
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=heuristic.is_multi_part,
            complexity=heuristic.complexity,
            relationship=heuristic.relationship,
            components=heuristic.components,
            mode="fallback",
            status="failed",
            error=reason,
            prompt_tokens=prompt_tokens,
            latency_ms=int((time.monotonic() - started) * 1000),
            cost_usd=compute_cost(model_name, prompt_tokens, 0),
        )

    completion_tokens = count_tokens(str(raw))
    latency_ms = int((time.monotonic() - started) * 1000)
    cost = compute_cost(model_name, prompt_tokens, completion_tokens)

    # Validate & normalize components cleanly while preventing empty/duplicate entries.
    normalized: list[QuestionComponent] = []
    seen_q: set[str] = set()
    for entry in parsed.components[:max_components]:
        sub_q = _ensure_question_mark(entry.question)
        key = re.sub(r"[^a-z0-9]+", " ", sub_q.lower()).strip()
        if not key or key in seen_q:
            continue
        seen_q.add(key)
        idx = len(normalized) + 1
        valid_ids = {f"c{j}" for j in range(1, idx)}
        deps = [d for d in entry.depends_on if d in valid_ids]
        hints = [h for h in entry.target_documents if h in document_names] if document_names else []
        if not hints and document_names:
            hints = _extract_doc_hints(sub_q, document_names)
        normalized.append(
            QuestionComponent(
                id=f"c{idx}",
                question=sub_q,
                kind=entry.kind,
                evidence_required=entry.evidence_required.strip() or _default_evidence_required(sub_q, entry.kind),
                depends_on=deps,
                constraints=[_clean_whitespace(c) for c in entry.constraints if _clean_whitespace(c)],
                target_documents=hints,
                source_span=_clean_whitespace(entry.source_span) or sub_q,
            )
        )

    if not normalized:
        return QuestionDecomposition(
            original_question=question,
            is_multi_part=heuristic.is_multi_part,
            complexity=heuristic.complexity,
            relationship=heuristic.relationship,
            components=heuristic.components,
            mode="fallback",
            status="failed",
            error="decomposition returned no usable components",
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            latency_ms=latency_ms,
            cost_usd=cost,
        )

    is_multi = len(normalized) > 1
    complexity = parsed.complexity if is_multi else "single"
    return QuestionDecomposition(
        original_question=question,
        is_multi_part=is_multi,
        complexity=complexity,
        relationship=parsed.relationship.strip() or ("independent_parts" if is_multi else "single_intent"),
        components=normalized,
        mode="model",
        status="ok",
        error=None,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        latency_ms=latency_ms,
        cost_usd=cost,
    )
