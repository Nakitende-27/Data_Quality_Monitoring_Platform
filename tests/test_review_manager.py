import pandas as pd
import pytest
from src.models import CorrectionSuggestion
from src.review_manager import ReviewManager

@pytest.fixture
def sample_data():
    return pd.DataFrame({
        "name": ["John", "Mary", "Peter"],
        "age": [25, None, 40]
    })

@pytest.fixture
def sample_suggestion():
    return CorrectionSuggestion(
        column="age",
        row_index=1,
        original_value=None,
        suggested_value=30,
        explanation="Suggested median value.",
        rule_name="missing_values"
    )

def test_approve_applies_correction_to_working_copy(
    sample_data, sample_suggestion
):
    manager = ReviewManager(
        sample_data,
        [sample_suggestion]
    )

    manager.approve(sample_suggestion.suggestion_id)

    assert manager.working_data.iloc[1]["age"] == 30
    assert sample_suggestion.status == "approved"

def test_reject_does_not_modify_working_data(
    sample_data, sample_suggestion
):
    manager = ReviewManager(
        sample_data,
        [sample_suggestion]
    )

    manager.reject(sample_suggestion.suggestion_id)

    assert pd.isna(manager.working_data.iloc[1]["age"])
    assert sample_suggestion.status == "rejected"

def test_original_dataset_remains_unchanged(
    sample_data, sample_suggestion
):
    original_copy = sample_data.copy(deep=True)

    manager = ReviewManager(
        sample_data,
        [sample_suggestion]
    )

    manager.approve(sample_suggestion.suggestion_id)

    pd.testing.assert_frame_equal(
        sample_data,
        original_copy
    )

def test_unknown_suggestion_id_raises_error(sample_data):
    manager = ReviewManager(sample_data, [])

    with pytest.raises(KeyError):
        manager.approve("unknown-id")

def test_already_reviewed_suggestion_cannot_be_approved_again(
    sample_data, sample_suggestion
):
    manager = ReviewManager(
        sample_data,
        [sample_suggestion]
    )

    manager.approve(sample_suggestion.suggestion_id)

    with pytest.raises(ValueError):
        manager.approve(sample_suggestion.suggestion_id)

def test_stale_suggestion_is_not_applied(sample_data, sample_suggestion):
    manager = ReviewManager(
        sample_data,
        [sample_suggestion]
    )

    # Simulate another change to the working dataset.
    manager.working_data.iloc[1, 1] = 35

    with pytest.raises(ValueError):
        manager.approve(sample_suggestion.suggestion_id)

    assert manager.working_data.iloc[1]["age"] == 35
    assert sample_suggestion.status == "pending"

def test_get_working_data_returns_a_separate_copy(
    sample_data, sample_suggestion
):
    manager = ReviewManager(
        sample_data,
        [sample_suggestion]
    )

    returned_data = manager.get_working_data()
    returned_data.iloc[0, 0] = "Changed"

    assert manager.working_data.iloc[0, 0] == "John"

def test_approve_rejects_nonexistent_column(sample_data):
    suggestion = CorrectionSuggestion(
        column="salary",
        row_index=1,
        original_value=None,
        suggested_value=500,
        explanation="Suggested value.",
        rule_name="missing_values"
    )

    manager = ReviewManager(sample_data, [suggestion])

    with pytest.raises(ValueError, match="does not exist"):
        manager.approve(suggestion.suggestion_id)

    assert suggestion.status == "pending"


def test_approve_rejects_invalid_row_position(sample_data):
    suggestion = CorrectionSuggestion(
        column="age",
        row_index=10,
        original_value=None,
        suggested_value=30,
        explanation="Suggested value.",
        rule_name="missing_values"
    )

    manager = ReviewManager(sample_data, [suggestion])

    with pytest.raises(ValueError, match="Invalid row position"):
        manager.approve(suggestion.suggestion_id)

    assert suggestion.status == "pending"
