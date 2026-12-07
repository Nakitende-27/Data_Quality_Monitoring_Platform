import pandas as pd
import pytest

from src.validation_engine import ValidationEngine
from src.validation_config import ValidationConfig

def test_engine_runs_all_six_validation_rules():
    dataframe = pd.DataFrame({
        "id": [1, 2, 2, 4],
        "age": [25, None, "unknown", 40],
        "income": [100, -10, 500, 200],
        "gender": ["Male", "Female", "Unknown", "Male"],
        "visit_date": [
            "2026-01-01",
            "invalid-date",
            "2026-03-01",
            "2026-04-01"
        ]
    })

    config = ValidationConfig(
        duplicate_subset=["id"],
        numeric_ranges={"income": (0, 1000)},
        expected_types={"age": "integer"},
        allowed_categories={
            "gender": ["Male", "Female"]
        },
        date_formats={
            "visit_date": "%Y-%m-%d"
        }
    )

    engine = ValidationEngine()
    findings = engine.validate(dataframe, config)

    detected_rules = {
        finding.rule_name for finding in findings
    }

    assert detected_rules == {
        "missing_values",
        "duplicates",
        "data_types",
        "numeric_ranges",
        "categories",
        "dates"
    }


def test_engine_respects_disabled_rules():
    dataframe = pd.DataFrame({
        "age": [None, 25]
    })

    config = ValidationConfig(
        enabled_rules={"duplicates"}
    )

    engine = ValidationEngine()
    findings = engine.validate(dataframe, config)

    assert findings == []


def test_engine_returns_empty_list_for_clean_dataset():
    dataframe = pd.DataFrame({
        "name": ["John", "Mary"],
        "age": [25, 30]
    })

    config = ValidationConfig()

    engine = ValidationEngine()
    findings = engine.validate(dataframe, config)

    assert findings == []


def test_engine_rejects_non_dataframe_input():
    engine = ValidationEngine()
    config = ValidationConfig()

    with pytest.raises(TypeError):
        engine.validate(
            ["John", "Mary"],
            config
        )


def test_engine_rejects_invalid_configuration():
    dataframe = pd.DataFrame({
        "age": [25, 30]
    })

    engine = ValidationEngine()

    with pytest.raises(TypeError):
        engine.validate(dataframe, {})


def test_engine_supports_custom_rule_objects():
    from src.rules.missing_values import MissingValuesRule

    dataframe = pd.DataFrame({
        "name": ["John", None]
    })

    config = ValidationConfig()

    engine = ValidationEngine(
        rules=[MissingValuesRule()]
    )

    findings = engine.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].rule_name == "missing_values"
