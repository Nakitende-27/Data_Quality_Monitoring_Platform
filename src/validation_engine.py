import pandas as pd
from src.models import ValidationFinding
from src.validation_config import ValidationConfig
from src.rules.base_rule import ValidationRule

from src.rules.missing_values import MissingValuesRule
from src.rules.duplicates import DuplicateRecordsRule
from src.rules.data_types import DataTypeRule
from src.rules.numeric_ranges import NumericRangeRule
from src.rules.categories import CategoryConsistencyRule
from src.rules.dates import DateValidationRule
from src.severity_calculator import SeverityCalculator


class ValidationEngine:
    """Coordinate the execution of dataset validation rules."""

    def __init__(
        self,
        rules: list[ValidationRule] | None = None
    ):
        """Initialize the engine with available validation rules."""

        self.rules = rules if rules is not None else [
            MissingValuesRule(),
            DuplicateRecordsRule(),
            DataTypeRule(),
            NumericRangeRule(),
            CategoryConsistencyRule(),
            DateValidationRule()
        ]

        self.severity_calculator = SeverityCalculator()

    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """Run enabled validation rules and combine their findings."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if not isinstance(config, ValidationConfig):
            raise TypeError(
                "Configuration must be a ValidationConfig object."
            )

        all_findings = []

        for rule in self.rules:
            findings = rule.validate(dataframe, config)
            all_findings.extend(findings)

        # Recalculate severity for each finding.
        for finding in all_findings:
            finding.severity = self.severity_calculator.calculate(
                issue_count=finding.issue_count,
                total_records=len(dataframe)
            )

        return all_findings
