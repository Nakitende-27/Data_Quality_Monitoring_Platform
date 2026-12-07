
from src.models import ValidationFinding, CorrectionSuggestion


def test_create_validation_finding():
    finding = ValidationFinding(
        rule_name="MissingValuesRule",
        message="Missing values detected",
        severity="High",
        column="Household Income",
        affected_rows=[2, 5, 8]
    )

    assert finding.rule_name == "MissingValuesRule"
    assert finding.column == "Household Income"
    assert finding.issue_count == 3


def test_finding_without_affected_rows():
    finding = ValidationFinding(
        rule_name="DateValidationRule",
        message="Invalid date format",
        severity="Medium"
    )

    assert finding.issue_count == 0
    assert finding.column is None


def test_create_correction_suggestion():
    suggestion = CorrectionSuggestion(
        column="District",
        row_index=4,
        original_value="kampala",
        suggested_value="Kampala",
        explanation="Standardise district name capitalisation.",
        rule_name="CategoryConsistencyRule"
    )

    assert suggestion.column == "District"
    assert suggestion.original_value == "kampala"
    assert suggestion.suggested_value == "Kampala"
    assert suggestion.status == "pending"


def test_suggestions_have_unique_ids():
    suggestion1 = CorrectionSuggestion(
        column="Age",
        row_index=2,
        original_value=-5,
        suggested_value=5,
        explanation="Example suggestion",
        rule_name="NumericRangeRule"
    )

    suggestion2 = CorrectionSuggestion(
        column="Age",
        row_index=3,
        original_value=-10,
        suggested_value=10,
        explanation="Example suggestion",
        rule_name="NumericRangeRule"
    )

    assert suggestion1.suggestion_id != suggestion2.suggestion_id


def test_suggestion_has_independent_status():
    suggestion1 = CorrectionSuggestion(
        column="District",
        row_index=1,
        original_value="kampala",
        suggested_value="Kampala",
        explanation="Standardise category.",
        rule_name="CategoryConsistencyRule"
    )

    suggestion2 = CorrectionSuggestion(
        column="District",
        row_index=2,
        original_value="wakiso",
        suggested_value="Wakiso",
        explanation="Standardise category.",
        rule_name="CategoryConsistencyRule"
    )

    suggestion1.status = "approved"

    assert suggestion1.status == "approved"
    assert suggestion2.status == "pending"
