from app.services.chunking import PageText, chunk_pages
from app.services.citations import grounding, parse_headline, parse_markers, split_sentences
from app.services.rerank import mmr, reciprocal_rank_fusion


def test_rrf_fuses_rankings():
    out = reciprocal_rank_fusion([["a", "b", "c"], ["b", "a", "d"]])
    assert out[0] in {"a", "b"}
    assert set(out) == {"a", "b", "c", "d"}


def test_mmr_respects_top_n():
    emb = {"a": [1.0, 0.0], "b": [0.9, 0.1], "c": [0.0, 1.0]}
    out = mmr(["a", "b", "c"], emb, [1.0, 0.0], 2)
    assert len(out) == 2
    assert "a" in out


def test_citation_markers_and_grounding():
    answer = "HEADLINE: 42\n\nRevenue was 42 [1]. Costs rose [9]."
    assert parse_markers(answer, 2) == [1]
    supported, total = grounding(answer, {1})
    assert supported == 1 and total == 2


def test_parse_headline():
    headline, body = parse_headline("HEADLINE: $1.2M\n\nThe revenue grew [1].")
    assert headline == "$1.2M"
    assert "revenue grew" in body


def test_chunking_splits_on_paragraphs():
    pages = [PageText(page_no=1, text="First para. Second sentence.\n\nSecond para here.")]
    chunks = chunk_pages(pages, target=6, overlap=1)
    assert len(chunks) >= 2
    assert all(c.text for c in chunks)
