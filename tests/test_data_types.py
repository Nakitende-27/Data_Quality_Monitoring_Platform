import pandas as pd
import pytest

from src.rules.data_types import DataTypeRule
from src.validation_config import ValidationConfig

def test_detects_invalid_integer_values():
    dataframe = pd.DataFrame({
        "age": [25, "twenty", 30.5, 40]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].column == "age"
    assert findings[0].affected_rows == [1, 2]


def test_accepts_valid_integer_values():
    dataframe = pd.DataFrame({
        "age": [25, "30", 40]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_detects_invalid_numeric_values():
    dataframe = pd.DataFrame({
        "income": [1000, "unknown", 2500]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"income": "numeric"}
    )

    findings = rule.validate(dataframe, config)

    assert findings[0].affected_rows == [1]


def test_detects_invalid_date_values():
    dataframe = pd.DataFrame({
        "date": ["2026-01-01", "not-a-date", "2026-03-15"]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"date": "date"}
    )

    findings = rule.validate(dataframe, config)

    assert findings[0].affected_rows == [1]


def test_ignores_missing_values():
    dataframe = pd.DataFrame({
        "age": [25, None, 30]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_skips_disabled_rule():
    dataframe = pd.DataFrame({
        "age": ["invalid"]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        enabled_rules={"missing_values"},
        expected_types={"age": "integer"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_rejects_unsupported_data_type():
    dataframe = pd.DataFrame({
        "age": [25, 30]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"age": "currency"}
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)


def test_rejects_unknown_column():
    dataframe = pd.DataFrame({
        "age": [25, 30]
    })

    rule = DataTypeRule()
    config = ValidationConfig(
        expected_types={"salary": "integer"}
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)
