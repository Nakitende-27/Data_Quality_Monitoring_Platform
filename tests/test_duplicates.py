import pandas as pd
import pytest

from src.rules.duplicates import DuplicateRecordsRule
from src.validation_config import ValidationConfig

def test_detects_duplicate_rows():
    dataframe = pd.DataFrame({
        "household_id": ["HH001", "HH002", "HH001"],
        "name": ["John", "Mary", "John"]
    })

    rule = DuplicateRecordsRule()
    config = ValidationConfig()

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].rule_name == "duplicates"
    assert findings[0].affected_rows == [0, 2]


def test_returns_empty_when_no_duplicates():
    dataframe = pd.DataFrame({
        "household_id": ["HH001", "HH002", "HH003"],
        "name": ["John", "Mary", "Peter"]
    })

    rule = DuplicateRecordsRule()
    config = ValidationConfig()

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_detects_duplicates_using_selected_columns():
    dataframe = pd.DataFrame({
        "household_id": ["HH001", "HH002", "HH001"],
        "name": ["John", "Mary", "James"]
    })

    rule = DuplicateRecordsRule()
    config = ValidationConfig(
        duplicate_subset=["household_id"]
    )

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].affected_rows == [0, 2]


def test_skips_disabled_rule():
    dataframe = pd.DataFrame({
        "household_id": ["HH001", "HH001"]
    })

    rule = DuplicateRecordsRule()
    config = ValidationConfig(
        enabled_rules={"missing_values"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_rejects_unknown_duplicate_columns():
    dataframe = pd.DataFrame({
        "household_id": ["HH001", "HH002"]
    })

    rule = DuplicateRecordsRule()
    config = ValidationConfig(
        duplicate_subset=["unknown_column"]
    )

    with pytest.raises(ValueError):
        rule.validate(dataframe, config)
