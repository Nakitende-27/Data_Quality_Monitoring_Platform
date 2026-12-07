
import pytest

from src.validation_config import ValidationConfig


def test_default_configuration():
    config = ValidationConfig()

    assert len(config.enabled_rules) == 6
    assert config.is_rule_enabled("missing_values")
    assert config.is_rule_enabled("duplicates")


def test_disable_validation_rule():
    config = ValidationConfig(
        enabled_rules={"missing_values", "duplicates"}
    )

    assert config.is_rule_enabled("missing_values")
    assert not config.is_rule_enabled("dates")


def test_numeric_range_configuration():
    config = ValidationConfig(
        numeric_ranges={
            "Age": (18, 100),
            "Income": (0, None)
        }
    )

    assert config.get_numeric_range("Age") == (18, 100)
    assert config.get_numeric_range("Income") == (0, None)


def test_allowed_categories_configuration():
    config = ValidationConfig(
        allowed_categories={
            "District": ["Kampala", "Wakiso", "Gulu"]
        }
    )

    assert config.get_allowed_categories("District") == [
        "Kampala", "Wakiso", "Gulu"
    ]


def test_reject_invalid_rule():
    with pytest.raises(ValueError, match="Unsupported validation rules"):
        ValidationConfig(
            enabled_rules={"missing_values", "invalid_rule"}
        )


def test_reject_invalid_numeric_range():
    with pytest.raises(ValueError, match="Minimum value cannot exceed maximum"):
        ValidationConfig(
            numeric_ranges={"Age": (100, 18)}
        )


def test_unknown_column_returns_no_numeric_range():
    config = ValidationConfig()

    assert config.get_numeric_range("Unknown") is None


def test_unknown_column_returns_empty_categories():
    config = ValidationConfig()

    assert config.get_allowed_categories("Unknown") == []
