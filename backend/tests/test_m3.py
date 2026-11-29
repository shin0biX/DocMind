from app.services.extract import confidence, preset_fields, verify_quote
from app.services.question_bank import parse_questions


def test_presets():
    assert "vendor" in preset_fields("invoice")
    assert "governing_law" in preset_fields("contract")


def test_verify_quote():
    assert verify_quote("Total: $1,200", "Invoice\nTotal: $1,200\nThank you")
    assert not verify_quote("not present", "Invoice Total: $1,200")


def test_parse_questions():
    text = "1. What is the total?\n- Who is the vendor?\n\nWhat is the total?\n"
    assert parse_questions(text) == ["What is the total?", "Who is the vendor?"]


def test_confidence():
    assert confidence("value", True) == "high"
    assert confidence("value", False) == "low"
    assert confidence(None, True) == "low"
