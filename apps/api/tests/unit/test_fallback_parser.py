from app.integrations.llm.fallback import fallback_parse


def test_parses_occasion_and_budget() -> None:
    brief = fallback_parse("I need an outfit for a beach wedding under ₹6000")
    assert brief.occasion == "wedding"
    assert brief.budget_max == 6000
    assert "occasion" not in brief.missing_fields
    assert "budget" not in brief.missing_fields


def test_defaults_when_nothing_recognized() -> None:
    brief = fallback_parse("surprise me")
    assert brief.occasion == "casual"
    assert brief.budget_max == 6000
    assert "occasion" in brief.missing_fields
    assert "budget" in brief.missing_fields


def test_extracts_gender_and_colors() -> None:
    brief = fallback_parse("office outfit for men in navy and charcoal, under 8000")
    assert brief.occasion == "office"
    assert brief.gender == "men"
    assert "navy" in brief.preferred_colors
    assert "charcoal" in brief.preferred_colors
    assert brief.budget_max == 8000


def test_comma_separated_budget() -> None:
    brief = fallback_parse("festive look under ₹12,500")
    assert brief.occasion == "festive"
    assert brief.budget_max == 12500


def test_women_is_not_matched_as_men() -> None:
    """Regression test: "women" contains "men" as a substring, so naive
    substring matching against gender synonyms used to misfire."""
    brief = fallback_parse("office outfit for women in navy, under 5000")
    assert brief.gender == "women"
