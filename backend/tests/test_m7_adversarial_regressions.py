"""Permanent M7 adversarial & multi-format regression suite (zero external API keys required)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import settings
from app.providers.llm.fake import FakeLLMProvider
from app.services.budget import compute_cost
from app.services.chunking import chunk_pages
from app.services.citations import parse_markers, split_sentences
from app.services.coverage import evaluate_coverage
from app.services.decomposition import decompose_question
from app.services.ingest import (
    parse_docx,
    parse_pdf,
    parse_pptx,
    parse_xlsx,
    tesseract_ocr_pdf_pages,
)
from app.services.rerank import (
    blended_relevance_scores,
    lexical_rerank_with_scores,
    mmr,
)
from app.services.retrieval import (
    Retrieved,
    detect_source_contradictions,
    evaluate_abstention,
)
from app.services.verify import verify_claim, verify_claims

from evals.corpus import build_all_eval_corpus
from evals.run_evals import EvalRow, evaluate_gate, load_dataset, summarize_results


def test_dataset_schema_completeness_and_independence():
    rows = load_dataset()
    assert len(rows) >= 100
    assert len({r["id"] for r in rows}) == len(rows)

    statuses = {"supported", "partial", "not_answerable"}
    seen_formats = set()
    seen_tags = set()
    for r in rows:
        assert r.get("original_question") == r.get("question")
        assert isinstance(r.get("relevant_document_ids"), list) and r["relevant_document_ids"]
        assert r.get("expected_answer_status") in statuses
        assert r.get("expected_abstention") in {"none", "partial", "whole"}
        assert isinstance(r.get("expected_components"), list) and r["expected_components"]
        assert isinstance(r.get("expected_decomposition"), dict)
        seen_formats.add(r.get("format"))
        seen_tags.add(r.get("baseline_tag"))

    assert {"m1", "m6", "m7"} <= seen_tags
    assert {"pdf", "pdf_table", "scanned_pdf", "docx", "xlsx", "pptx", "txt", "multi_format"} <= seen_formats


@pytest.mark.asyncio
async def test_adversarial_decomposition_guards_conditions_and_preambles():
    fake = FakeLLMProvider()

    # Multi-doc scope preamble must not leak unrelated filenames into every sub-question
    d_scope = await decompose_question(
        "Across incident_postmortem.pdf and vendor_security_addendum.txt, what was the root cause and what hardware token vendor is listed?",
        document_names=["incident_postmortem.pdf", "vendor_security_addendum.txt"],
        provider=fake,
    )
    assert d_scope.is_multi_part is True
    assert len(d_scope.components) == 2
    assert "vendor_security_addendum" not in d_scope.components[0].question.lower()
    assert "incident_postmortem" not in d_scope.components[1].question.lower()

    # Conditional "if not" dependency link preserved
    d_cond = await decompose_question(
        "Does atlas_amendment_v2.pdf waive the security-incident cap, and if not what cap replaces USD 2,500,000?",
        document_names=["atlas_amendment_v2.pdf"],
        provider=fake,
    )
    assert d_cond.is_multi_part is True
    assert d_cond.complexity == "conditional"
    assert d_cond.components[1].depends_on == ["c1"]

    # Enumerated 1) 2) 3) cross-format questions decomposed into c1, c2, c3
    d_enum = await decompose_question(
        "1) What is the DR RPO in architecture_briefing.pptx?\n"
        "2) What was Incident Response spend in quarterly_ops_budget.xlsx?\n"
        "3) When does battery replacement occur in scanned_field_audit.pdf?",
        document_names=["architecture_briefing.pptx", "quarterly_ops_budget.xlsx", "scanned_field_audit.pdf"],
        provider=fake,
    )
    assert len(d_enum.components) == 3
    assert [c.id for c in d_enum.components] == ["c1", "c2", "c3"]


def test_adversarial_numeric_negation_and_date_verification():
    evidence = (
        "Employees shall not export customer databases onto unencrypted USB drives. "
        "Helios North America entities settle wire invoices Net 20 days with a 1.25% late surcharge. "
        "Legacy XML-RPC importer reached end-of-life on 2026-06-30."
    )
    # Wrong numeric surcharge
    bad_num = verify_claim("Helios North America settles invoices with a 1.75% late surcharge [1].", evidence)
    assert bad_num.status == "unsupported"
    assert "num:1.75" in bad_num.missing_atoms

    # Wrong settlement days
    bad_days = verify_claim("Helios North America settles invoices Net 35 days [1].", evidence)
    assert bad_days.status == "unsupported"
    assert "num:35" in bad_days.missing_atoms

    # Wrong ISO date
    bad_date = verify_claim("XML-RPC importer reached end-of-life on 2026-09-30 [1].", evidence)
    assert bad_date.status != "supported"
    assert any(a.startswith("date:") for a in bad_date.missing_atoms)

    # Structural tags ([c1], 2), v1, filename.pdf) do not create spurious numeric mismatches
    struct_ok = verify_claim(
        "2) [c1] In security_policy_guide.docx v1 vs. legacy rules, Helios North America settles Net 20 days with 1.25% surcharge [1].",
        evidence,
    )
    assert struct_ok.missing_atoms == []
    assert not struct_ok.conclusive_mismatch


def test_adversarial_contradictions_across_versions_and_non_collision():
    # Version / cross-format conflict (DOCX 90d vs Manual 60d access review) must trigger
    c_docx = Retrieved(
        id="c_docx", document_id="d1", document_name="security_policy_guide.docx",
        text="Production workforce access reviews execute quarterly (every 90 days) across all systems.",
        page_start=1, page_end=1, section_title="Access Review", bboxes=[],
    )
    c_manual = Retrieved(
        id="c_manual", document_id="d2", document_name="enterprise_ops_manual.pdf",
        text="| Tier-1 Production | 10 minutes | Every 60 days | A. Gomez |",
        page_start=3, page_end=3, section_title=None, bboxes=[],
    )
    conflicts = detect_source_contradictions([c_docx, c_manual], "What is the Production access review cadence?")
    assert len(conflicts) == 1
    assert "days" in conflicts[0]["reason"]

    # Non-conflicting separate clauses sharing "prior written notice" inside one contract must NOT collide
    c_nr = Retrieved(
        id="c_nr", document_id="d3", document_name="atlas_contract_v1.pdf",
        text="Renewal requires written non-renewal notice at least 45 days prior to expiration.",
        page_start=1, page_end=1, section_title=None, bboxes=[],
    )
    c_aud = Retrieved(
        id="c_aud", document_id="d3", document_name="atlas_contract_v1.pdf",
        text="Customer may perform one annual security audit on 30 days prior written notice.",
        page_start=5, page_end=5, section_title=None, bboxes=[],
    )
    assert detect_source_contradictions([c_nr, c_aud], "What is the non-renewal notice deadline?") == []


def test_blended_mmr_preserves_cross_boundary_clause_over_short_banner():
    # Regression for Section 5 boundary starvation (m24 / m45) under local hash embeddings
    qvec = [1.0, 0.0]
    embeddings = {
        "banner": [0.95, 0.0],  # Artificially high cosine due to filename words
        "sec5_p2": [0.85, 0.1],
        "sec5_p3": [0.80, 0.2],  # Very close in embedding space to sec5_p2 (redundant under pure vector MMR)
        "unrelated_billing": [0.50, -0.8],
    }
    texts = {
        "banner": "Atlas Platform Agreement v1",
        "sec5_p2": "5. Aggregate Liability Cap and Exceptions. Except for uncapped intellectual property",
        "sec5_p3": "indemnification obligations, aggregate cumulative liability is capped at USD 2,500,000 and excludes consequential damages.",
        "unrelated_billing": "7. Invoicing and Payment Terms. Invoices are payable Net 30 days.",
    }
    q = "What are the indirect or consequential damages and aggregate liability cap rules?"
    lex = dict(lexical_rerank_with_scores(q, list(texts.items()), len(texts)))
    rel = blended_relevance_scores(list(texts), embeddings, qvec, lex, texts)
    top3 = mmr(list(texts), embeddings, qvec, top_n=3, relevance_scores=rel)
    assert "sec5_p3" in top3


def test_cross_encoder_abstention_gate_and_coverage_incompleteness(monkeypatch):
    monkeypatch.setattr(settings, "rerank_min_score", 0.0)
    monkeypatch.setattr(settings, "rerank_lexical_min_score", 0.22)
    monkeypatch.setattr(settings, "local_min_similarity", 0.12)

    # Low cross-encoder score without strict lexical match must abstain even when vector sim is high
    abstain, reason = evaluate_abstention(
        strict_lexical_hits=0,
        lexical_strong=True,
        best_similarity=0.32,
        embedding_provider="local",
        best_rerank_score=-2.42,
        rerank_backend="cross_encoder",
        content_coverage=0.5,
        query_token_count=6,
    )
    assert abstain is True
    assert "cross-encoder" in reason

    # Entity-anchored boilerplate trap guard (< 0.065 cosine with missing core concepts)
    abstain_ent, _ = evaluate_abstention(
        strict_lexical_hits=0,
        lexical_strong=True,
        best_similarity=0.045,
        embedding_provider="local",
        best_rerank_score=0.45,
        rerank_backend="lexical",
        content_coverage=0.50,
        query_token_count=6,
    )
    assert abstain_ent is True

    # Multi-part incomplete coverage keeps supported c1 intact and never sets fully_grounded=True
    from app.services.decomposition import QuestionComponent, QuestionDecomposition
    from app.services.retrieval import ComponentRetrievalResult, RetrievalBundle

    dec = QuestionDecomposition(
        original_question="What is X and what is Y?",
        is_multi_part=True,
        complexity="compound",
        relationship="independent_parts",
        components=[
            QuestionComponent(id="c1", question="What is X?"),
            QuestionComponent(id="c2", question="What is Y?"),
        ],
    )
    ch1 = Retrieved(
        id="ch1", document_id="doc1", document_name="doc1.pdf",
        text="X is Net 30 days.", page_start=1, page_end=1, section_title=None, bboxes=[],
        component_ids=["c1"],
    )
    bundle = RetrievalBundle(
        chunks=[ch1],
        abstained=False,
        components=[
            ComponentRetrievalResult(component_id="c1", question="What is X?", abstained=False, chunk_ids=["ch1"]),
            ComponentRetrievalResult(component_id="c2", question="What is Y?", abstained=True, abstain_reason="no match"),
        ],
    )
    ans = "- [c1] X is Net 30 days [1].\n- [c2] The sources do not state Y."
    checks = verify_claims(ans, {1: ch1.text}, set(parse_markers(ans, 1)))
    cov = evaluate_coverage(decomposition=dec, bundle=bundle, chunks=[ch1], answer=ans, checks=checks)
    assert cov.answer_status == "partial"
    assert cov.fully_grounded is False
    assert [c.status for c in cov.components] == ["supported", "not_answerable"]
    assert cov.grounding["unsupported"] == 0


def test_multiformat_corpus_parsers_and_scanned_ocr():
    docs = build_all_eval_corpus()
    # DOCX with headings + table
    docx_pages = parse_docx(str(docs["security_policy_guide.docx"]))
    assert len(docx_pages) >= 1 and "FileVault" in docx_pages[0].text and "|" in docx_pages[0].text
    assert all(ch.page_start <= ch.page_end for ch in chunk_pages(docx_pages))

    # XLSX multi-sheet Markdown tables
    xlsx_pages = parse_xlsx(str(docs["quarterly_ops_budget.xlsx"]))
    xlsx_text = "\n".join(p.text for p in xlsx_pages)
    assert "Q3_Spend" in xlsx_text and "SLA_Credits" in xlsx_text and "158400" in xlsx_text

    # PPTX slides + speaker notes + table
    pptx_pages = parse_pptx(str(docs["architecture_briefing.pptx"]))
    assert len(pptx_pages) == 5
    assert "Platform Architecture Team" in pptx_pages[0].text
    assert "|" in pptx_pages[4].text

    # Long manual PDF tables on pages 3 & 9
    man_pages = parse_pdf(str(docs["enterprise_ops_manual.pdf"]))
    assert len(man_pages) == 10
    assert "Tier-1 Production" in man_pages[2].text and "60 days" in man_pages[2].text
    assert "Financial Ledgers" in man_pages[8].text and "7 years" in man_pages[8].text

    # Scanned PDF always detected as image-only; when tesseract installed, OCR recovers real text
    raw_scanned = parse_pdf(str(docs["scanned_field_audit.pdf"]))
    assert all(p.is_scanned for p in raw_scanned)
    if shutil.which("tesseract"):
        ocr_pages = tesseract_ocr_pdf_pages(str(docs["scanned_field_audit.pdf"]), raw_scanned)
        joined = "\n".join(p.text for p in ocr_pages)
        assert "18 hours" in joined and "420 kW" in joined and "1500" in joined


def test_unknown_pricing_never_reported_as_zero_and_regression_gate():
    assert compute_cost("completely-unknown-custom-model-v9", 1000, 500) is None

    row = EvalRow(
        question="What is X?",
        document="doc.pdf",
        qtype="lookup",
        gold_pages=[1],
        retrieved_pages=[1],
        abstained=False,
        valid_markers=1,
        total_markers=1,
        supported_claims=1,
        total_claims=1,
        latency_ms=42.0,
        cost_usd=None,
        cost_status="unknown",
        pricing_unknown_models=["completely-unknown-custom-model-v9"],
    )
    summary = summarize_results([row])
    assert summary["mean_cost_usd"] is None
    assert summary["total_cost_usd"] is None
    assert summary["unknown_pricing_models"] == ["completely-unknown-custom-model-v9"]
    assert summary["cost_status_counts"] == {"unknown": 1}

    # Verify evaluate_gate flags metric regressions cleanly without false-failing on timing
    good_metrics = {
        "hit_at_5": 0.98,
        "hit_at_10": 1.0,
        "mrr": 0.90,
        "component_retrieval_recall": 0.99,
        "decomposition_precision": 0.99,
        "decomposition_recall": 0.99,
        "abstention_accuracy": 0.92,
        "false_abstain_rate": 0.0,
        "claim_verification": {"accuracy": 0.55},
        "by_type": {"lookup": {"hit_at_5": 0.90}},
    }
    assert evaluate_gate(good_metrics, baseline_metrics=good_metrics) == []

    regressed = dict(good_metrics, hit_at_5=0.80, by_type={"lookup": {"hit_at_5": 0.70}})
    failures = evaluate_gate(regressed, baseline_metrics=good_metrics)
    assert any("hit_at_5" in f for f in failures)
    assert any("lookup.hit_at_5" in f for f in failures)


def test_sentence_splitter_abbreviations_and_structural_headers():
    text = (
        "HEADLINE: Notice Comparison\n\n"
        "**[c1] What is the notice deadline?**\n"
        "- Amendment No. 1 vs. prior draft changes net terms [1].\n"
        "**Comparison:**\n"
    )
    sents = split_sentences(text)
    assert sents == ["- Amendment No. 1 vs. prior draft changes net terms [1]."]
