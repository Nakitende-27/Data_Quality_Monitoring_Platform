import pandas as pd
import pytest
from src.quality_score import QualityScoreCalculator
from src.validation_config import ValidationConfig
from src.validation_engine import ValidationEngine

def test_clean_dataset_receives_full_quality_score():
    dataframe = pd.DataFrame({
        "name": ["John", "Mary", "Peter"],
        "age": [25, 30, 35]
    })

    config = ValidationConfig()
    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["overall_score"] == 100.0
    assert result["applicable_rules"] == 2
    assert result["rule_scores"]["missing_values"] == 100.0
    assert result["rule_scores"]["duplicates"] == 100.0


def test_missing_values_reduce_quality_score():
    dataframe = pd.DataFrame({
        "age": [20, None, 30, 40]
    })

    config = ValidationConfig()
    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["rule_scores"]["missing_values"] == 75.0
    assert result["overall_score"] == 87.5


def test_duplicate_records_reduce_quality_score():
    dataframe = pd.DataFrame({
        "id": [1, 1, 2]
    })

    config = ValidationConfig()
    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["rule_scores"]["duplicates"] == pytest.approx(
        33.33, abs=0.01
    )


def test_data_type_score_uses_configured_columns():
    dataframe = pd.DataFrame({
        "age": ["25", "unknown", None]
    })

    config = ValidationConfig(
        enabled_rules={"data_types"},
        expected_types={"age": "integer"}
    )

    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["rule_scores"]["data_types"] == 50.0
    assert result["overall_score"] == 50.0


def test_disabled_rules_are_excluded_from_score():
    dataframe = pd.DataFrame({
        "age": [20, None, 30]
    })

    config = ValidationConfig(
        enabled_rules={"duplicates"}
    )

    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert "missing_values" not in result["rule_scores"]
    assert result["overall_score"] == 100.0
    assert result["applicable_rules"] == 1


def test_no_applicable_rules_returns_none_score():
    dataframe = pd.DataFrame({
        "gender": ["Male", "Female"]
    })

    config = ValidationConfig(
        enabled_rules={"categories"}
    )

    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["overall_score"] is None
    assert result["applicable_rules"] == 0
    assert result["rule_scores"] == {}


def test_calculator_rejects_non_dataframe_input():
    config = ValidationConfig()

    with pytest.raises(TypeError):
        QualityScoreCalculator().calculate(
            ["John", "Mary"], [], config
        )


def test_numeric_range_score_uses_configured_limits():
    dataframe = pd.DataFrame({
        "age": [20, 30, 80]
    })

    config = ValidationConfig(
        enabled_rules={"numeric_ranges"},
        numeric_ranges={"age": (18, 65)}
    )

    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["rule_scores"]["numeric_ranges"] == pytest.approx(
        66.67, abs=0.01
    )
    assert result["overall_score"] == pytest.approx(
        66.67, abs=0.01
    )


def test_category_score_uses_configured_categories():
    dataframe = pd.DataFrame({
        "district": ["Kampala", "Unknown", "Wakiso"]
    })

    config = ValidationConfig(
        enabled_rules={"categories"},
        allowed_categories={
            "district": ["Kampala", "Wakiso", "Gulu"]
        }
    )

    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["rule_scores"]["categories"] == pytest.approx(
        66.67, abs=0.01
    )
    assert result["overall_score"] == pytest.approx(
        66.67, abs=0.01
    )


def test_date_score_uses_configured_date_formats():
    dataframe = pd.DataFrame({
        "registration_date": [
            "2026-12-07",
            "2026/12/08",
            None
        ]
    })

    config = ValidationConfig(
        enabled_rules={"dates"},
        date_formats={
            "registration_date": "%Y-%m-%d"
        }
    )

    findings = ValidationEngine().validate(dataframe, config)

    result = QualityScoreCalculator().calculate(
        dataframe, findings, config
    )

    assert result["rule_scores"]["dates"] == 50.0
    assert result["overall_score"] == 50.0


def test_empty_dataset_returns_no_applicable_score():
    dataframe = pd.DataFrame({
        "age": pd.Series(dtype="float64")
    })

    config = ValidationConfig()

    result = QualityScoreCalculator().calculate(
        dataframe, [], config
    )

    assert result["overall_score"] is None
    assert result["applicable_rules"] == 0
    assert result["rule_scores"] == {}
