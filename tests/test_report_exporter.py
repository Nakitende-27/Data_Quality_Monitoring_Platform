from io import BytesIO
import pandas as pd
import pytest

from src.models import (
    ValidationFinding,
    CorrectionSuggestion
)
from src.report_exporter import ReportExporter


@pytest.fixture
def exporter():
    return ReportExporter()


@pytest.fixture
def sample_findings():
    return [
        ValidationFinding(
            rule_name="missing_values",
            message="Missing values detected.",
            severity="warning",
            column="age",
            affected_rows=[1, 3]
        )
    ]


@pytest.fixture
def sample_suggestions():
    return [
        CorrectionSuggestion(
            column="age",
            row_index=1,
            original_value=None,
            suggested_value=30,
            explanation="Suggested median value.",
            rule_name="missing_values",
            status="approved"
        )
    ]


@pytest.fixture
def sample_quality_score():
    return {
        "overall_score": 95.0,
        "rule_scores": {
            "missing_values": 90.0,
            "duplicates": 100.0
        },
        "applicable_rules": 2
    }


@pytest.fixture
def sample_dataset():
    return pd.DataFrame({
        "name": ["John", "Mary"],
        "age": [25, 30]
    })


def test_findings_are_converted_to_dataframe(
    exporter, sample_findings
):
    result = exporter.findings_to_dataframe(sample_findings)

    assert len(result) == 1
    assert result.loc[0, "rule_name"] == "missing_values"
    assert result.loc[0, "issue_count"] == 2


def test_empty_findings_return_dataframe_with_columns(exporter):
    result = exporter.findings_to_dataframe([])

    assert result.empty
    assert "rule_name" in result.columns


def test_suggestions_are_converted_to_dataframe(
    exporter, sample_suggestions
):
    result = exporter.suggestions_to_dataframe(
        sample_suggestions
    )

    assert len(result) == 1
    assert result.loc[0, "suggested_value"] == 30
    assert result.loc[0, "status"] == "approved"


def test_quality_score_is_converted_to_dataframe(
    exporter, sample_quality_score
):
    result = exporter.quality_score_to_dataframe(
        sample_quality_score
    )

    assert len(result) == 4
    assert result.loc[0, "score"] == 95.0


def test_csv_export_returns_readable_bytes(
    exporter, sample_dataset
):
    result = exporter.export_csv(sample_dataset)

    assert isinstance(result, bytes)

    restored = pd.read_csv(BytesIO(result))

    assert restored.equals(sample_dataset)


def test_csv_export_rejects_non_dataframe(exporter):
    with pytest.raises(TypeError):
        exporter.export_csv(["John", "Mary"])


def test_excel_export_contains_all_four_sheets(
    exporter,
    sample_findings,
    sample_suggestions,
    sample_quality_score,
    sample_dataset
):
    result = exporter.export_excel(
        sample_findings,
        sample_suggestions,
        sample_quality_score,
        sample_dataset
    )

    workbook = pd.ExcelFile(BytesIO(result))

    assert set(workbook.sheet_names) == {
        "Validation Findings",
        "Correction Suggestions",
        "Quality Score",
        "Reviewed Dataset"
    }


def test_excel_export_preserves_reviewed_dataset(
    exporter,
    sample_findings,
    sample_suggestions,
    sample_quality_score,
    sample_dataset
):
    result = exporter.export_excel(
        sample_findings,
        sample_suggestions,
        sample_quality_score,
        sample_dataset
    )

    restored = pd.read_excel(
        BytesIO(result),
        sheet_name="Reviewed Dataset"
    )

    pd.testing.assert_frame_equal(
        restored,
        sample_dataset
    )


def test_excel_export_rejects_invalid_dataset(
    exporter,
    sample_findings,
    sample_suggestions,
    sample_quality_score
):
    with pytest.raises(TypeError):
        exporter.export_excel(
            sample_findings,
            sample_suggestions,
            sample_quality_score,
            ["John", "Mary"]
        )


def test_empty_suggestions_return_dataframe_with_columns(exporter):
    result = exporter.suggestions_to_dataframe([])

    assert result.empty
    assert "suggestion_id" in result.columns
    assert "status" in result.columns


def test_excel_export_handles_empty_findings_and_suggestions(
    exporter,
    sample_quality_score,
    sample_dataset
):
    result = exporter.export_excel(
        [],
        [],
        sample_quality_score,
        sample_dataset
    )

    workbook = pd.ExcelFile(BytesIO(result))

    assert set(workbook.sheet_names) == {
        "Validation Findings",
        "Correction Suggestions",
        "Quality Score",
        "Reviewed Dataset"
    }
