import pandas as pd
import pytest
from src.rules.dates import DateValidationRule
from src.validation_config import ValidationConfig

def test_detects_invalid_dates():
    dataframe = pd.DataFrame({
        "visit_date": [
            "2026-01-15",
            "15/02/2026",
            "2026-03-20"
        ]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={"visit_date": "%Y-%m-%d"}
    )

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].column == "visit_date"
    assert findings[0].affected_rows == [1]


def test_accepts_valid_dates():
    dataframe = pd.DataFrame({
        "visit_date": [
            "2026-01-15",
            "2026-02-15",
            "2026-03-20"
        ]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={"visit_date": "%Y-%m-%d"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_supports_different_date_formats():
    dataframe = pd.DataFrame({
        "start_date": ["15/01/2026", "20/02/2026"],
        "end_date": ["2026-03-15", "2026-04-20"]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={
            "start_date": "%d/%m/%Y",
            "end_date": "%Y-%m-%d"
        }
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_ignores_missing_dates():
    dataframe = pd.DataFrame({
        "visit_date": ["2026-01-15", None, "2026-03-20"]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={"visit_date": "%Y-%m-%d"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_detects_impossible_calendar_dates():
    dataframe = pd.DataFrame({
        "visit_date": ["2026-02-28", "2026-02-30"]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={"visit_date": "%Y-%m-%d"}
    )

    findings = rule.validate(dataframe, config)

    assert findings[0].affected_rows == [1]


def test_skips_disabled_rule():
    dataframe = pd.DataFrame({
        "visit_date": ["invalid-date"]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        enabled_rules={"missing_values"},
        date_formats={"visit_date": "%Y-%m-%d"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_rejects_unknown_column():
    dataframe = pd.DataFrame({
        "visit_date": ["2026-01-15"]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={"registration_date": "%Y-%m-%d"}
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)


def test_rejects_empty_date_format():
    dataframe = pd.DataFrame({
        "visit_date": ["2026-01-15"]
    })

    rule = DateValidationRule()
    config = ValidationConfig(
        date_formats={"visit_date": ""}
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)
