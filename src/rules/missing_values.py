
import pandas as pd

from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule


class MissingValuesRule(ValidationRule):
    """Identify missing values in dataset columns."""

    @property
    def name(self) -> str:
        return "missing_values"

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Return findings for columns containing missing values."""

        findings = []

        # Check whether this rule is enabled.
        if not config.is_rule_enabled(self.name):
            return findings

        # Examine each column for missing values.
        for column in dataframe.columns:
            missing_mask = dataframe[column].isna()

            affected_rows = [
                position
                for position, is_missing in enumerate(missing_mask)
                if is_missing
            ]

            if affected_rows:
                findings.append(
                    ValidationFinding(
                        rule_name=self.name,
                        message=(
                            f"Column '{column}' contains "
                            f"{len(affected_rows)} missing values."
                        ),
                        severity="high",
                        column=column,
                        affected_rows=affected_rows
                    )
                )

        return findings
