import pandas as pd
from src.models import ValidationFinding
from src.validation_config import ValidationConfig

class QualityScoreCalculator:
    """Calculate a dataset quality score from configured validation rules."""

    def calculate(
        self,
        dataframe: pd.DataFrame,
        findings: list[ValidationFinding],
        config: ValidationConfig
    ) -> dict:
        """
        Calculate rule-level pass rates and an overall quality score.

        The overall score is the unweighted average of applicable
        rule-level pass rates. It is expressed as a percentage.
        """

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if not isinstance(config, ValidationConfig):
            raise TypeError(
                "Configuration must be a ValidationConfig object."
            )

        findings_by_rule = {}

        for finding in findings:
            findings_by_rule.setdefault(
                finding.rule_name, []
            ).append(finding)

        rule_scores = {}

        # Missing values: every cell is checked.
        if config.is_rule_enabled("missing_values"):
            total_checks = dataframe.size

            if total_checks > 0:
                issue_cells = {
                    (finding.column, row)
                    for finding in findings_by_rule.get(
                        "missing_values", []
                    )
                    for row in finding.affected_rows
                }

                issue_count = len(issue_cells)

                rule_scores["missing_values"] = (
                    (total_checks - issue_count) / total_checks
                ) * 100

        # Duplicates: every record is checked.
        if (
            config.is_rule_enabled("duplicates")
            and len(dataframe) > 0
        ):
            duplicate_rows = {
                row
                for finding in findings_by_rule.get(
                    "duplicates", []
                )
                for row in finding.affected_rows
            }

            rule_scores["duplicates"] = (
                (len(dataframe) - len(duplicate_rows))
                / len(dataframe)
            ) * 100

        # Data types: configured columns, excluding missing values.
        if (
            config.is_rule_enabled("data_types")
            and config.expected_types
        ):
            columns = list(config.expected_types)

            self._validate_columns(dataframe, columns)

            total_checks = sum(
                dataframe[column].notna().sum()
                for column in columns
            )

            if total_checks > 0:
                issue_cells = self._get_issue_cells(
                    findings_by_rule.get("data_types", [])
                )

                rule_scores["data_types"] = (
                    (total_checks - len(issue_cells))
                    / total_checks
                ) * 100

        # Numeric ranges: configured numeric columns.
        if (
            config.is_rule_enabled("numeric_ranges")
            and config.numeric_ranges
        ):
            columns = list(config.numeric_ranges)

            self._validate_columns(dataframe, columns)

            total_checks = sum(
                pd.to_numeric(
                    dataframe[column], errors="coerce"
                ).notna().sum()
                for column in columns
            )

            if total_checks > 0:
                issue_cells = self._get_issue_cells(
                    findings_by_rule.get("numeric_ranges", [])
                )

                rule_scores["numeric_ranges"] = (
                    (total_checks - len(issue_cells))
                    / total_checks
                ) * 100

        # Categories: configured columns, excluding missing values.
        if (
            config.is_rule_enabled("categories")
            and config.allowed_categories
        ):
            columns = list(config.allowed_categories)

            self._validate_columns(dataframe, columns)

            total_checks = sum(
                dataframe[column].notna().sum()
                for column in columns
            )

            if total_checks > 0:
                issue_cells = self._get_issue_cells(
                    findings_by_rule.get("categories", [])
                )

                rule_scores["categories"] = (
                    (total_checks - len(issue_cells))
                    / total_checks
                ) * 100

        # Dates: configured columns, excluding missing values.
        if (
            config.is_rule_enabled("dates")
            and config.date_formats
        ):
            columns = list(config.date_formats)

            self._validate_columns(dataframe, columns)

            total_checks = sum(
                dataframe[column].notna().sum()
                for column in columns
            )

            if total_checks > 0:
                issue_cells = self._get_issue_cells(
                    findings_by_rule.get("dates", [])
                )

                rule_scores["dates"] = (
                    (total_checks - len(issue_cells))
                    / total_checks
                ) * 100

        if rule_scores:
            overall_score = sum(
                rule_scores.values()
            ) / len(rule_scores)
        else:
            overall_score = None

        return {
            "overall_score": (
                round(overall_score, 2)
                if overall_score is not None
                else None
            ),
            "rule_scores": {
                rule: round(score, 2)
                for rule, score in rule_scores.items()
            },
            "applicable_rules": len(rule_scores)
        }

    @staticmethod
    def _get_issue_cells(
        findings: list[ValidationFinding]
    ) -> set[tuple[str, int]]:
        """Return unique column and row combinations with issues."""

        return {
            (finding.column, row)
            for finding in findings
            for row in finding.affected_rows
        }

    @staticmethod
    def _validate_columns(
        dataframe: pd.DataFrame,
        columns: list[str]
    ) -> None:
        """Ensure all configured columns exist in the dataset."""

        unknown_columns = set(columns) - set(dataframe.columns)

        if unknown_columns:
            raise ValueError(
                f"Unknown columns in configuration: "
                f"{sorted(unknown_columns)}"
            )