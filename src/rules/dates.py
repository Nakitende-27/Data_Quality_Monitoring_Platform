import pandas as pd
from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule

class DateValidationRule(ValidationRule):
    """Identify dates that do not match configured date formats."""

    @property
    def name(self) -> str:
        return "dates"

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Return findings for invalid date values."""

        findings = []

        if not config.is_rule_enabled(self.name):
            return findings

        for column, date_format in config.date_formats.items():

            if column not in dataframe.columns:
                raise ValueError(
                    f"Configured column '{column}' was not found."
                )

            if not date_format:
                raise ValueError(
                    f"A date format must be provided for '{column}'."
                )

            # Parse dates using the format supplied by the user.
            parsed_dates = pd.to_datetime(
                dataframe[column],
                format=date_format,
                errors="coerce"
            )

            # Missing values are handled by MissingValuesRule.
            invalid_mask = (
                dataframe[column].notna()
                & parsed_dates.isna()
            )

            affected_rows = [
                position
                for position, is_invalid in enumerate(invalid_mask)
                if is_invalid
            ]

            if affected_rows:
                findings.append(
                    ValidationFinding(
                        rule_name=self.name,
                        message=(
                            f"Column '{column}' contains "
                            f"{len(affected_rows)} dates that do not "
                            f"match the expected format "
                            f"'{date_format}'."
                        ),
                        severity="medium",
                        column=column,
                        affected_rows=affected_rows
                    )
                )

        return findings
