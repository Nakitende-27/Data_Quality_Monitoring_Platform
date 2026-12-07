import pandas as pd
from src.models import CorrectionSuggestion

class ReviewManager:
    """Manage user reviews and application of correction suggestions."""

    def __init__(
        self,
        dataframe: pd.DataFrame,
        suggestions: list[CorrectionSuggestion]
    ):
        """Create a working copy and store correction suggestions."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        self.original_data = dataframe
        self.working_data = dataframe.copy(deep=True)
        self.suggestions = list(suggestions)

    def _get_suggestion(
        self,
        suggestion_id: str
    ) -> CorrectionSuggestion:
        """Find a suggestion using its unique ID."""

        for suggestion in self.suggestions:
            if suggestion.suggestion_id == suggestion_id:
                return suggestion

        raise KeyError(
            f"Suggestion '{suggestion_id}' was not found."
        )

    def _check_pending(
        self,
        suggestion: CorrectionSuggestion
    ) -> None:
        """Ensure that a suggestion has not already been reviewed."""

        if suggestion.status != "pending":
            raise ValueError(
                "This suggestion has already been reviewed."
            )

    def approve(self, suggestion_id: str) -> CorrectionSuggestion:
        """Approve a suggestion and apply it to the working copy."""

        suggestion = self._get_suggestion(suggestion_id)
        self._check_pending(suggestion)

        if suggestion.column not in self.working_data.columns:
            raise ValueError(
                f"Column '{suggestion.column}' does not exist."
            )

        row_position = suggestion.row_index
        column_position = self.working_data.columns.get_loc(
            suggestion.column
        )

        if not 0 <= row_position < len(self.working_data):
            raise ValueError("Invalid row position.")

        current_value = self.working_data.iat[
            row_position,
            column_position
        ]

        original_value = suggestion.original_value

        # Check whether the cell still contains the expected value.
        if pd.isna(current_value) and pd.isna(original_value):
            values_match = True
        else:
            values_match = current_value == original_value

        if not values_match:
            raise ValueError(
                "The original cell value has changed. "
                "This suggestion cannot be applied safely."
            )

        self.working_data.iat[
            row_position,
            column_position
        ] = suggestion.suggested_value

        suggestion.status = "approved"

        return suggestion

    def reject(self, suggestion_id: str) -> CorrectionSuggestion:
        """Reject a suggestion without modifying the working dataset."""

        suggestion = self._get_suggestion(suggestion_id)
        self._check_pending(suggestion)

        suggestion.status = "rejected"

        return suggestion

    def get_working_data(self) -> pd.DataFrame:
        """Return a copy of the reviewed working dataset."""

        return self.working_data.copy(deep=True)
