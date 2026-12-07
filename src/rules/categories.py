import pandas as pd

from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule

class CategoryConsistencyRule(ValidationRule):
    """Identify values that do not match allowed categories."""

    @property
    def name(self) -> str:
        return "categories"

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Return findings for values outside allowed categories."""

        findings = []

        if not config.is_rule_enabled(self.name):
            return findings

        for column in config.allowed_categories:

            if column not in dataframe.columns:
                raise ValueError(
                    f"Configured column '{column}' was not found."
                )

            allowed_values = config.get_allowed_categories(column)

            if not allowed_values:
                continue

            # Missing values are handled by MissingValuesRule.
            invalid_mask = (
                dataframe[column].notna()
                & ~dataframe[column].isin(allowed_values)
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
                            f"{len(affected_rows)} values outside "
                            f"the permitted categories: "
                            f"{allowed_values}."
                        ),
                        severity="medium",
                        column=column,
                        affected_rows=affected_rows
                    )
                )

        return findings
