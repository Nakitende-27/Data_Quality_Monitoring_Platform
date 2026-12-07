import pandas as pd
import pytest

from src.models import ValidationFinding, CorrectionSuggestion
from src.recommendation_engine import RecommendationEngine
from src.validation_config import ValidationConfig


@pytest.fixture
def recommendation_engine():
    return RecommendationEngine()


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "age": [20, 30, None, 40, 50],
        "district": [
            "Kampala",
            "Wakiso",
            "Kampala",
            "Wakiso",
            "Kampala"
        ]
    })


def test_recommendation_engine_initializes(recommendation_engine):
    assert isinstance(recommendation_engine, RecommendationEngine)


def test_suggests_median_for_missing_numeric_values(
    recommendation_engine,
    sample_dataframe
):
    findings = [
        ValidationFinding(
            rule_name="missing_values",
            message="Column 'age' contains 1 missing value.",
            severity="high",
            column="age",
            affected_rows=[2]
        )
    ]

    suggestions = recommendation_engine.generate(
        sample_dataframe,
        findings,
        ValidationConfig()
    )

    age_suggestions = [
        suggestion for suggestion in suggestions
        if suggestion.column == "age"
    ]

    assert len(age_suggestions) == 1
    assert age_suggestions[0].row_index == 2
    assert age_suggestions[0].suggested_value == 35
    assert age_suggestions[0].status == "pending"


def test_suggests_mode_for_missing_categorical_values(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "district": [
            "Kampala",
            None,
            "Wakiso",
            "Kampala",
            "Kampala"
        ]
    })

    findings = [
        ValidationFinding(
            rule_name="missing_values",
            message="Missing district.",
            severity="high",
            column="district",
            affected_rows=[1]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe,
        findings,
        ValidationConfig()
    )

    assert len(suggestions) == 1
    assert suggestions[0].column == "district"
    assert suggestions[0].row_index == 1
    assert suggestions[0].suggested_value == "Kampala"


def test_does_not_suggest_when_numeric_column_has_no_valid_values(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "age": [None, None, None]
    })

    findings = [
        ValidationFinding(
            rule_name="missing_values",
            message="All age values are missing.",
            severity="high",
            column="age",
            affected_rows=[0, 1, 2]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe,
        findings,
        ValidationConfig()
    )

    assert suggestions == []


def test_does_not_suggest_correction_for_duplicate_records(
    recommendation_engine,
    sample_dataframe
):
    findings = [
        ValidationFinding(
            rule_name="duplicates",
            message="Duplicate records detected.",
            severity="high",
            affected_rows=[0, 1]
        )
    ]

    suggestions = recommendation_engine.generate(
        sample_dataframe,
        findings,
        ValidationConfig()
    )

    assert suggestions == []


def test_suggestions_are_correction_suggestion_objects(
    recommendation_engine,
    sample_dataframe
):
    findings = [
        ValidationFinding(
            rule_name="missing_values",
            message="Missing age.",
            severity="high",
            column="age",
            affected_rows=[2]
        )
    ]

    suggestions = recommendation_engine.generate(
        sample_dataframe,
        findings,
        ValidationConfig()
    )

    assert all(
        isinstance(suggestion, CorrectionSuggestion)
        for suggestion in suggestions
    )
def test_suggests_clear_category_match(recommendation_engine):
    dataframe = pd.DataFrame({
        "district": ["Kampalaa", "Wakiso", "Gulu"]
    })

    config = ValidationConfig(
        allowed_categories={
            "district": ["Kampala", "Wakiso", "Gulu"]
        }
    )

    findings = [
        ValidationFinding(
            rule_name="categories",
            message="Invalid district category.",
            severity="medium",
            column="district",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == "Kampala"
    assert suggestions[0].original_value == "Kampalaa"
    assert suggestions[0].status == "pending"

def test_does_not_suggest_ambiguous_category_match(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "district": ["Kampal", "Wakiso"]
    })

    config = ValidationConfig(
        allowed_categories={
            "district": ["Kampala", "Kampalu"]
        }
    )

    findings = [
        ValidationFinding(
            rule_name="categories",
            message="Invalid district category.",
            severity="medium",
            column="district",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert suggestions == []

def test_does_not_suggest_distant_category_match(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "district": ["Unknown"]
    })

    config = ValidationConfig(
        allowed_categories={
            "district": ["Kampala", "Wakiso", "Gulu"]
        }
    )

    findings = [
        ValidationFinding(
            rule_name="categories",
            message="Invalid district category.",
            severity="medium",
            column="district",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert suggestions == []
def test_suggests_integer_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "age": ["25"]
    })

    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid integer value.",
            severity="high",
            column="age",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == 25
    assert suggestions[0].original_value == "25"
    assert suggestions[0].status == "pending"


def test_suggests_float_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "income": ["2500.75"]
    })

    config = ValidationConfig(
        expected_types={"income": "float"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid float value.",
            severity="high",
            column="income",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == 2500.75


def test_suggests_boolean_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "verified": ["TRUE"]
    })

    config = ValidationConfig(
        expected_types={"verified": "boolean"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid boolean value.",
            severity="high",
            column="verified",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value is True


def test_suggests_datetime_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "registration_date": ["2026-12-07"]
    })

    config = ValidationConfig(
        expected_types={"registration_date": "datetime"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid datetime value.",
            severity="high",
            column="registration_date",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == pd.Timestamp(
        "2026-12-07"
    )


def test_does_not_suggest_lossy_integer_conversion(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "age": ["25.7"]
    })

    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid integer value.",
            severity="high",
            column="age",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert suggestions == []


def test_does_not_suggest_invalid_numeric_conversion(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "age": ["twenty"]
    })

    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid integer value.",
            severity="high",
            column="age",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert suggestions == []
