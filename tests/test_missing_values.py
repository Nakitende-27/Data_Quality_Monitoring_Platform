import pandas as pd

from src.rules.missing_values import MissingValuesRule
from src.validation_config import ValidationConfig


def test_detects_missing_values():
    dataframe = pd.DataFrame({
        "name": ["John", None, "Mary"],
        "age": [25, 30, None]
    })

    rule = MissingValuesRule()
    config = ValidationConfig()

    findings = rule.validate(dataframe, config)

    assert len(findings) == 2
    assert findings[0].column == "name"
    assert findings[0].affected_rows == [1]
    assert findings[1].column == "age"
    assert findings[1].affected_rows == [2]


def test_returns_empty_when_no_missing_values():
    dataframe = pd.DataFrame({
        "name": ["John", "Mary"],
        "age": [25, 30]
    })

    rule = MissingValuesRule()
    config = ValidationConfig()

    findings = rule.validate(dataframe, config)

    assert findings == []


def test_skips_disabled_rule():
    dataframe = pd.DataFrame({
        "name": ["John", None]
    })

    rule = MissingValuesRule()
    config = ValidationConfig(
        enabled_rules={"duplicates"}
    )

    findings = rule.validate(dataframe, config)

    assert findings == []
