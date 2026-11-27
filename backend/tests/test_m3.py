from app.services.extract import confidence, preset_fields, verify_quote


def test_presets():
    assert "vendor" in preset_fields("invoice")
    assert "governing_law" in preset_fields("contract")


def test_verify_quote():
    assert verify_quote("Total: $1,200", "Invoice\nTotal: $1,200\nThank you")
    assert not verify_quote("not present", "Invoice Total: $1,200")


def test_confidence():
    assert confidence("value", True) == "high"
    assert confidence("value", False) == "low"
    assert confidence(None, True) == "low"
