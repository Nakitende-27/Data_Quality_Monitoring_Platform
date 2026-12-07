import pandas as pd
import pytest

from src.rules.numeric_ranges import NumericRangeRule
from src.validation_config import ValidationConfig


def test_detects_values_outside_range():
    dataframe = pd.DataFrame({
        "age": [15, 25, 130, 40, -5]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"age": (0, 120)}
    )

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].column == "age"
    assert findings[0].affected_rows == [2, 4]


def test_accepts_values_within_range():
    dataframe = pd.DataFrame({
        "age": [0, 25, 60, 120]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"age": (0, 120)}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_supports_minimum_only():
    dataframe = pd.DataFrame({
        "income": [-100, 500, 1000]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"income": (0, None)}
    )

    findings = rule.validate(dataframe, config)

    assert findings[0].affected_rows == [0]


def test_supports_maximum_only():
    dataframe = pd.DataFrame({
        "age": [20, 50, 130]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"age": (None, 120)}
    )

    findings = rule.validate(dataframe, config)

    assert findings[0].affected_rows == [2]


def test_ignores_missing_and_non_numeric_values():
    dataframe = pd.DataFrame({
        "age": [25, None, "unknown", 130]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"age": (0, 120)}
    )

    findings = rule.validate(dataframe, config)

    assert findings[0].affected_rows == [3]


def test_skips_disabled_rule():
    dataframe = pd.DataFrame({
        "age": [-5, 25]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        enabled_rules={"missing_values"},
        numeric_ranges={"age": (0, 120)}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_rejects_unknown_column():
    dataframe = pd.DataFrame({
        "age": [25, 30]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"income": (0, 10000)}
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)


def test_handles_column_with_no_configured_bounds():
    dataframe = pd.DataFrame({
        "age": [-5, 25, 130]
    })

    rule = NumericRangeRule()
    config = ValidationConfig(
        numeric_ranges={"age": (None, None)}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []
