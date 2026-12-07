import pandas as pd
import pytest
from src.rules.categories import CategoryConsistencyRule
from src.validation_config import ValidationConfig

def test_detects_invalid_categories():
    dataframe = pd.DataFrame({
        "gender": ["Male", "Female", "M", "Other"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        allowed_categories={
            "gender": ["Male", "Female", "Other"]
        }
    )

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].column == "gender"
    assert findings[0].affected_rows == [2]


def test_accepts_valid_categories():
    dataframe = pd.DataFrame({
        "gender": ["Male", "Female", "Other"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        allowed_categories={
            "gender": ["Male", "Female", "Other"]
        }
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_ignores_missing_values():
    dataframe = pd.DataFrame({
        "gender": ["Male", None, "Female"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        allowed_categories={
            "gender": ["Male", "Female"]
        }
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_checks_multiple_columns():
    dataframe = pd.DataFrame({
        "gender": ["Male", "Unknown"],
        "district": ["Kampala", "Wakiso"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        allowed_categories={
            "gender": ["Male", "Female"],
            "district": ["Kampala", "Mukono"]
        }
    )

    findings = rule.validate(dataframe, config)

    assert len(findings) == 2
    assert findings[0].column == "gender"
    assert findings[1].column == "district"


def test_skips_disabled_rule():
    dataframe = pd.DataFrame({
        "gender": ["Unknown"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        enabled_rules={"missing_values"},
        allowed_categories={
            "gender": ["Male", "Female"]
        }
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_rejects_unknown_column():
    dataframe = pd.DataFrame({
        "gender": ["Male"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        allowed_categories={
            "district": ["Kampala", "Wakiso"]
        }
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)


def test_skips_empty_allowed_categories():
    dataframe = pd.DataFrame({
        "gender": ["Male", "Female"]
    })

    rule = CategoryConsistencyRule()
    config = ValidationConfig(
        allowed_categories={"gender": []}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []
