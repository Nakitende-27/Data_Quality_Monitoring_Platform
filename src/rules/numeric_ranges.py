import pandas as pd
from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule

class NumericRangeRule(ValidationRule):
    """Identify numerical values outside configured ranges."""

    @property
    def name(self) -> str:
        return "numeric_ranges"

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Return findings for values outside configured ranges."""

        findings = []

        if not config.is_rule_enabled(self.name):
            return findings

        for column in config.numeric_ranges:

            if column not in dataframe.columns:
                raise ValueError(
                    f"Configured column '{column}' was not found."
                )

            minimum, maximum = config.get_numeric_range(column)

            if minimum is None and maximum is None:
                continue

            # Convert values for comparison without changing the dataset.
            numeric_values = pd.to_numeric(
                dataframe[column],
                errors="coerce"
            )

            invalid_rows = []

            for position, value in enumerate(numeric_values):

                # Missing and non-numeric values are handled by
                # the missing-value and data-type rules.
                if pd.isna(value):
                    continue

                below_minimum = (
                    minimum is not None and value < minimum
                )

                above_maximum = (
                    maximum is not None and value > maximum
                )

                if below_minimum or above_maximum:
                    invalid_rows.append(position)

            if invalid_rows:
                findings.append(
                    ValidationFinding(
                        rule_name=self.name,
                        message=(
                            f"Column '{column}' contains "
                            f"{len(invalid_rows)} values outside "
                            f"the configured range "
                            f"({minimum} to {maximum})."
                        ),
                        severity="high",
                        column=column,
                        affected_rows=invalid_rows
                    )
                )

        return findings
