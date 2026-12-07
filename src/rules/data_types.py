import pandas as pd

from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule

class DataTypeRule(ValidationRule):
    """Identify values that do not match configured data types."""

    SUPPORTED_TYPES = {
        "integer", "int",
        "float", "numeric",
        "string", "str",
        "boolean", "bool",
        "date", "datetime"
    }

    @property
    def name(self) -> str:
        return "data_types"

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Return findings for values with incorrect data types."""

        findings = []

        if not config.is_rule_enabled(self.name):
            return findings

        for column, expected_type in config.expected_types.items():

            if column not in dataframe.columns:
                raise ValueError(
                    f"Configured column '{column}' was not found."
                )

            expected_type = expected_type.lower().strip()

            if expected_type not in self.SUPPORTED_TYPES:
                raise ValueError(
                    f"Unsupported expected data type: {expected_type}"
                )

            invalid_rows = []

            for position, value in enumerate(dataframe[column]):

                # Missing values are handled by MissingValuesRule.
                if pd.isna(value):
                    continue

                valid = self._is_valid_value(value, expected_type)

                if not valid:
                    invalid_rows.append(position)

            if invalid_rows:
                findings.append(
                    ValidationFinding(
                        rule_name=self.name,
                        message=(
                            f"Column '{column}' contains "
                            f"{len(invalid_rows)} values that do not "
                            f"match the expected type '{expected_type}'."
                        ),
                        severity="high",
                        column=column,
                        affected_rows=invalid_rows
                    )
                )

        return findings

    @staticmethod
    def _is_valid_value(value, expected_type: str) -> bool:
        """Determine whether a value matches its expected type."""

        if expected_type in {"integer", "int"}:
            try:
                numeric_value = float(value)
                return (
                    pd.notna(numeric_value)
                    and numeric_value.is_integer()
                )
            except (ValueError, TypeError, OverflowError):
                return False

        if expected_type in {"float", "numeric"}:
            try:
                return bool(pd.notna(float(value)))
            except (ValueError, TypeError, OverflowError):
                return False

        if expected_type in {"string", "str"}:
            return isinstance(value, str)

        if expected_type in {"boolean", "bool"}:
            if isinstance(value, (bool,)):
                return True

            if isinstance(value, str):
                return value.strip().lower() in {
                    "true", "false"
                }

            return False

        if expected_type in {"date", "datetime"}:
            try:
                return not pd.isna(
                    pd.to_datetime(value, errors="coerce")
                )
            except (ValueError, TypeError, OverflowError):
                return False

        return False
