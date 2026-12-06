"""Citation marker hygiene: invented markers never reach the reader."""

from __future__ import annotations

from app.services.citations import StreamingMarkerFilter, strip_invalid_markers


def test_strip_invalid_markers_removes_invented_numbers_only():
    cleaned, removed = strip_invalid_markers("The term is 24 months [1] and renews [7].", {1, 2})
    assert removed == 1
    assert "[1]" in cleaned
    assert "[7]" not in cleaned
    assert cleaned.endswith("and renews.")


def test_strip_invalid_markers_leaves_valid_text_untouched():
    text = "Notice is 30 days [2]."
    cleaned, removed = strip_invalid_markers(text, {1, 2})
    assert (cleaned, removed) == (text, 0)


def test_streaming_filter_handles_markers_split_across_tokens():
    filt = StreamingMarkerFilter({1, 2})
    out = "".join(filt.feed(part) for part in ["The term is ", "24 mon", "ths [", "2", "].", " Done [", "9", "]."])
    out += filt.flush()
    assert "24 months [2]." in out
    assert "[9]" not in out
    assert filt.removed == 1


def test_streaming_filter_passes_ordinary_brackets():
    filt = StreamingMarkerFilter({1})
    out = "".join(filt.feed(part) for part in ["See [", "the appendix", "]. Then [1]."])
    out += filt.flush()
    assert "See [the appendix]" in out
    assert out.endswith("[1].")
    assert filt.removed == 0


def test_streaming_filter_drops_incomplete_trailing_marker():
    filt = StreamingMarkerFilter({1})
    out = filt.feed("The cap is [1] and see [4")
    out += filt.flush()
    assert out == "The cap is [1] and see "
    assert filt.removed == 1


def test_streaming_filter_counts_every_invented_marker():
    filt = StreamingMarkerFilter({1})
    out = "".join(filt.feed(t) for t in ["a [3] b [4] c [1]"])
    out += filt.flush()
    assert out == "a  b  c [1]"
    assert filt.removed == 2
