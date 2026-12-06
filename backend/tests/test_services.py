from app.services.chunking import PageText, chunk_pages
from app.services.citations import claims_breakdown, grounding, parse_headline, parse_markers
from app.services.general import is_greeting
from app.services.ingest import needs_ocr
from app.services.rerank import LocalReranker, lexical_rerank, mmr, reciprocal_rank_fusion
from app.services.retrieval import (
    EXHAUSTIVE_RE,
    OVERVIEW_RE,
    Retrieved,
    _balance_multi_doc,
    _has_strong_lexical_match,
    _or_tsquery_str,
    _sample_comprehensive_chunks,
    as_vector,
    is_comprehensive_query,
    should_abstain,
)
from app.services.routing import obvious_route
from app.services.text_structure import extract_questions, structure_text


def test_rrf_fuses_rankings():
    out = reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "d"]])
    assert out[0] in {"a", "b"}
    assert set(out) == {"a", "b", "c", "d"}


def test_mmr_respects_top_n():
    emb = {"a": [1.0, 0.0], "b": [0.9, 0.1], "c": [0.0, 1.0]}
    out = mmr(["a", "b", "c"], emb, [1.0, 0.0], 2)
    assert len(out) == 2
    assert "a" in out


def test_local_rerank_lexical_and_cross_encoder(monkeypatch):
    candidates = [
        ("c1", "Payment terms are described here."),
        ("c2", "Termination notice period is 30 days written notice."),
    ]
    out = lexical_rerank("termination notice period", candidates, 1)
    assert out == ["c2"]

    class _FakeCrossEncoder:
        def predict(self, pairs):
            return [0.9 if "Payment" in text else 0.1 for _, text in pairs]

    monkeypatch.setattr("app.services.rerank._load_cross_encoder", lambda _name: _FakeCrossEncoder())
    ranked = LocalReranker("fake-ce").score_sync("payment terms", candidates, 1)
    assert ranked == ["c1"]


def test_citation_markers_and_grounding():
    answer = "HEADLINE: 42\n\nRevenue was 42 [1]. Costs rose [9]."
    assert parse_markers(answer, 2) == [1]
    supported, total = grounding(answer, {1})
    assert supported == 1 and total == 2


def test_parse_headline():
    headline, body = parse_headline("HEADLINE: $1.2M\n\nThe revenue grew [1].")
    assert headline == "$1.2M"
    assert "revenue grew" in body
    assert parse_headline("HEADLINE: $48,500 [1]\n\nTotal.")[0] == "$48,500"


def test_greeting_detection():
    assert is_greeting("hey")
    assert is_greeting("Hello there")
    assert not is_greeting("What is the invoice total?")


def test_question_routing():
    assert obvious_route("who are you") == "general"
    assert obvious_route("hey") == "general"
    assert obvious_route("What is the invoice total in this PDF?") == "document"
    assert obvious_route("Summarize the contract") == "document"
    assert obvious_route("What is the capital of France?") is None


def test_needs_ocr_detects_text_and_image_only_pdfs(tmp_path):
    from PIL import Image, ImageDraw
    from reportlab.pdfgen import canvas

    text_pdf = tmp_path / "text.pdf"
    c = canvas.Canvas(str(text_pdf))
    c.drawString(72, 720, "This PDF has a real text layer for retrieval.")
    c.save()
    assert needs_ocr(str(text_pdf)) is False

    image = Image.new("RGB", (800, 1000), "white")
    ImageDraw.Draw(image).text((40, 40), "scanned page", fill="black")
    image_path = tmp_path / "page.png"
    image.save(image_path)
    scanned_pdf = tmp_path / "scanned.pdf"
    c = canvas.Canvas(str(scanned_pdf), pagesize=(400, 500))
    c.drawImage(str(image_path), 0, 0, width=400, height=500)
    c.save()
    assert needs_ocr(str(scanned_pdf)) is True


def test_as_vector_parses_pgvector_values():
    assert as_vector("[0.5,-0.25,1]") == [0.5, -0.25, 1.0]
    assert as_vector([1, 2]) == [1.0, 2.0]
    assert as_vector(None) == []


def test_should_abstain_rules():
    assert should_abstain([], 0.0, "fake") is True
    assert should_abstain([], 0.03, "local") is True
    assert should_abstain([], 0.5, "local") is False
    assert should_abstain([], 0.1, "openai") is True
    assert should_abstain([], 0.1, "gemini") is True
    assert should_abstain([], 0.5, "gemini") is False
    assert should_abstain(["c1"], 0.0, "openai") is False


def test_comprehensive_study_detection_and_sampling():
    assert is_comprehensive_query("teach me this pdf in detail") is True
    assert is_comprehensive_query("walk me through the whole ppt") is True
    assert is_comprehensive_query("explain this presentation step by step") is True
    assert is_comprehensive_query("what is the termination notice period?") is False

    chunks = [
        Retrieved(
            id=f"c{i}", document_id="doc1", document_name="deck.ppt",
            text=f"Slide {i} content " * 40, page_start=i, page_end=i,
            section_title=f"Slide {i}",
        )
        for i in range(1, 21)
    ]
    toks = {c.id: len(c.text) // 4 for c in chunks}
    # When total fits under budget, every chunk is preserved in order.
    full = _sample_comprehensive_chunks({"doc1": chunks}, toks, sum(toks.values()) + 100)
    assert len(full) == 20
    assert [c.id for c in full] == [c.id for c in chunks]

    # When exceeding budget, samples span start through end cleanly.
    sampled = _sample_comprehensive_chunks({"doc1": chunks}, toks, 1000)
    assert 2 <= len(sampled) < 20
    assert sampled[0].page_start == 1
    assert sampled[-1].page_start == 20


def test_exhaustive_query_and_multi_doc_balancing():
    assert EXHAUSTIVE_RE.search("list all gross misunderstandings in this unit")
    assert EXHAUSTIVE_RE.search("compare every requirement across both documents")
    assert not EXHAUSTIVE_RE.search("what is the invoice number?")

    meta = {
        f"d1_{i}": Retrieved(
            id=f"d1_{i}", document_id="d1", document_name="a.pdf",
            text="alpha", page_start=i, page_end=i, section_title=None,
        )
        for i in range(1, 8)
    }
    meta.update({
        f"d2_{i}": Retrieved(
            id=f"d2_{i}", document_id="d2", document_name="b.ppt",
            text="beta", page_start=i, page_end=i, section_title=None,
        )
        for i in range(1, 5)
    })
    # Even if ranked results are initially dominated by d1, balancing guarantees d2 chunks too.
    ranked = [f"d1_{i}" for i in range(1, 7)] + ["d2_1", "d2_2"]
    fused = ranked + ["d2_3", "d2_4"]
    balanced = _balance_multi_doc(ranked, fused, meta, ["d1", "d2"], target_n=10)
    assert "d2_1" in balanced and "d2_2" in balanced
    assert balanced[:6] == ranked[:6]  # Top relevance slots preserve original rank order


def test_chunk_pages_overlap_advances_page_start():
    # Six pages of plain prose (no markdown headings) must advance page_start across pages.
    pages = [
        PageText(
            page_no=i,
            text=f"Page {i} sentence alpha explaining component {i}. Page {i} sentence beta details.",
        )
        for i in range(1, 7)
    ]
    chunks = chunk_pages(pages, target=24, overlap=8)
    assert any(c.page_start >= 4 for c in chunks)
    assert chunks[-1].page_start >= 5


def test_relaxed_lexical_query_and_abstention_guard():
    q = "How many attention heads does the base Transformer use?"
    or_q = _or_tsquery_str(q)
    assert "attention" in or_q and "heads" in or_q and "many" not in or_q
    assert _has_strong_lexical_match(q, [], ["We employ h = 8 parallel attention heads."]) is True
    assert _has_strong_lexical_match(
        "What was the GPS latitude of the coffee shop next door on Tuesday?",
        [],
        ["In the next section we examine scaling."],
    ) is False


def test_local_embeddings_put_related_text_closer():
    import asyncio

    from app.providers.embeddings.local import LocalEmbeddingProvider

    async def embed():
        return await LocalEmbeddingProvider(dimension=256).embed([
            "the invoice total is one thousand dollars",
            "invoice total due is one thousand dollars",
            "the weather in paris is sunny today",
        ])

    a, b, c = asyncio.run(embed())
    dot = lambda x, y: sum(i * j for i, j in zip(x, y))
    assert dot(a, b) > dot(a, c)
    assert dot(a, b) > 0.5


def test_structure_text_marks_headings_and_items():
    raw = "Question Bank\nAnswers (Short Questions)\n1. First answer 20%\n2. Second answer\n"
    out = structure_text(raw)
    assert "## Answers (Short Questions)" in out
    assert "1. First answer 20%" in out.split("\n\n")


def test_structure_text_joins_split_heading_and_item_lines():
    raw = "Q. \nNo. \nShort Answer Questions \n1. \nClassify states. \n"
    blocks = structure_text(raw).split("\n\n")
    assert blocks[0] == "## Q. No. Short Answer Questions"
    assert blocks[1] == "1. Classify states."


def test_structure_text_is_idempotent():
    once = structure_text("Answers (Short Questions)\n1. 20%")
    assert structure_text(once) == once


def test_extract_questions_accepts_numbered_question_without_question_mark():
    page = structure_text(
        "Q. No. Long Answer Questions\n1. The matrix is given. Calculate (i) P."
    )
    assert extract_questions([page]) == ["The matrix is given. Calculate (i) P."]


def test_extract_questions_skips_answers_section():
    page = (
        "Short Answer Questions\n1. Define an absorbing state with an example. CO3\n"
        "2. Is the identity matrix regular? Give reason. CO3\n"
        "Answers (Short Questions)\n1. A state that cannot be left.\n2. Yes.\n"
    )
    questions = extract_questions([page])
    assert questions == [
        "Define an absorbing state with an example.",
        "Is the identity matrix regular? Give reason.",
    ]


def test_chunking_keeps_numbered_items_separate():
    page = PageText(
        page_no=4,
        text="## Answers\n\n8. 20%\n\n9. (0.6215, 0.1599, 0.2186)\n\n10. 0.16",
    )
    chunks = chunk_pages([page], target=500, overlap=10)
    texts = [c.text for c in chunks]
    assert "8. 20%" in texts
    assert all(c.section_title == "Answers" for c in chunks)


def test_chunking_splits_on_paragraphs():
    pages = [PageText(page_no=1, text="First para. Second sentence.\n\nSecond para here.")]
    chunks = chunk_pages(pages, target=6, overlap=1)
    assert len(chunks) >= 2
    assert all(c.text for c in chunks)


def test_chunking_tracks_sections_and_pages():
    pages = [
        PageText(page_no=1, text="## Budget\n\nTotal is 100.\n\n## Risks\n\nThe risk is fraud."),
        PageText(page_no=2, text="## Support\n\nEmail ops."),
    ]
    chunks = chunk_pages(pages, target=500, overlap=10)
    assert [c.section_title for c in chunks] == ["Budget", "Risks", "Support"]
    assert [c.page_start for c in chunks] == [1, 1, 2]
    assert all(c.text for c in chunks)


def test_grounding_ignores_marker_only_fragments():
    answer = "HEADLINE: 100\n\nTotal is 100. [1]"
    supported, total = grounding(answer, {1})
    assert (supported, total) == (1, 1)


def test_claims_breakdown_marks_supported_and_unsupported_sentences():
    answer = "HEADLINE: Status\n\nRevenue grew 18% [1]. Future plans remain unclear."
    claims = claims_breakdown(answer, {1})
    assert len(claims) == 2
    assert claims[0] == {"text": "Revenue grew 18% [1].", "supported": True, "markers": [1]}
    assert claims[1] == {"text": "Future plans remain unclear.", "supported": False, "markers": []}


def test_marker_opening_the_next_sentence_stays_with_its_own_clause():
    answer = (
        "HEADLINE: Notice\n\nEither party may terminate on 30 days written notice. [1] "
        "Termination for cause is effective immediately. [1]"
    )
    claims = claims_breakdown(answer, {1})
    assert [c["markers"] for c in claims] == [[1], [1]]
    assert claims[0]["text"].endswith("[1]")
    assert all(c["supported"] for c in claims)
    assert grounding(answer, {1}) == (2, 2)


def test_overview_regex_and_eight_doc_balancing():
    assert OVERVIEW_RE.search("what all these files are about??")
    assert OVERVIEW_RE.search("what are these files about")
    assert OVERVIEW_RE.search("what is in this project?")
    assert OVERVIEW_RE.search("tell me about all these documents")
    assert not OVERVIEW_RE.search("What is the invoice due date?")

    doc_ids = [f"doc_{i}" for i in range(8)]
    meta: dict[str, Retrieved] = {}
    for idx, did in enumerate(doc_ids):
        count = 12 if idx == 0 else 1
        for p in range(1, count + 1):
            cid = f"{did}_c{p}"
            meta[cid] = Retrieved(
                id=cid,
                document_id=did,
                document_name=f"file_{idx}.pdf",
                text=f"content for {did} page {p}",
                page_start=p,
                page_end=p,
                section_title=None,
            )

    ranked = [f"doc_0_c{p}" for p in range(1, 10)] + [f"doc_{i}_c1" for i in range(1, 5)]
    fused = ranked + [f"doc_{i}_c1" for i in range(5, 8)]
    balanced = _balance_multi_doc(ranked, fused, meta, doc_ids, target_n=24)
    represented = {meta[cid].document_id for cid in balanced}
    assert represented == set(doc_ids)
    assert balanced[:6] == ranked[:6]


def test_provenance_keeps_pages_inside_chunk_range():
    """Word boxes must stay within the chunk's page range.

    An earlier ingest wrote page_start = 1 for every chunk while the boxes and page_end
    were right, so citations jumped to page 1. This pins the invariant.
    """
    from app.services.chunking import attach_provenance

    pages = [
        PageText(
            page_no=i,
            text=f"Paragraph {i} alpha beta gamma. Paragraph {i} delta epsilon zeta.",
            width=600.0,
            height=800.0,
            words=[
                (10.0, 20.0, 60.0, 34.0, f"Paragraph {i} alpha beta gamma."),
                (10.0, 40.0, 60.0, 54.0, f"Paragraph {i} delta epsilon zeta."),
            ],
        )
        for i in range(1, 7)
    ]
    chunks = chunk_pages(pages, target=24, overlap=8)
    before = [(c.page_start, c.page_end) for c in chunks]
    attach_provenance(chunks, pages)

    assert [(c.page_start, c.page_end) for c in chunks] == before
    for chunk in chunks:
        box_pages = [box["page"] for box in chunk.bboxes]
        if not box_pages:
            continue
        assert chunk.page_start <= min(box_pages) <= max(box_pages) <= chunk.page_end
