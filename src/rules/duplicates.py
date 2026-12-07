import pandas as pd
from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule


class DuplicateRecordsRule(ValidationRule):
    """Identify duplicate records in a dataset."""

    @property
    def name(self) -> str:
        return "duplicates"

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Return findings for duplicate records."""

        findings = []

        if not config.is_rule_enabled(self.name):
            return findings

        # Use the configured columns, or examine the entire row.
        subset = config.duplicate_subset

        # Ensure configured columns exist in the dataset.
        if subset is not None:
            missing_columns = [
                column for column in subset
                if column not in dataframe.columns
            ]

            if missing_columns:
                raise ValueError(
                    f"Duplicate-check columns not found: {missing_columns}"
                )

        # keep=False identifies every occurrence of a duplicate.
        duplicate_mask = dataframe.duplicated(
            subset=subset,
            keep=False
        )

        affected_rows = [
            position
            for position, is_duplicate in enumerate(duplicate_mask)
            if is_duplicate
        ]

        if affected_rows:
            findings.append(
                ValidationFinding(
                    rule_name=self.name,
                    message=(
                        f"Dataset contains {len(affected_rows)} rows "
                        "involved in duplicate records."
                    ),
                    severity="high",
                    affected_rows=affected_rows
                )
            )

        return findings
