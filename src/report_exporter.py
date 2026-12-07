from io import BytesIO
import pandas as pd

from src.models import (ValidationFinding,CorrectionSuggestion)

class ReportExporter:
    """Prepare downloadable data quality reports."""

    FINDING_COLUMNS = [
        "rule_name",
        "message",
        "severity",
        "column",
        "affected_rows",
        "issue_count"
    ]

    SUGGESTION_COLUMNS = [
        "suggestion_id",
        "rule_name",
        "column",
        "row_index",
        "original_value",
        "suggested_value",
        "explanation",
        "status"
    ]

    def findings_to_dataframe(
        self,
        findings: list[ValidationFinding]
    ) -> pd.DataFrame:
        """Convert validation findings into a DataFrame."""

        records = []

        for finding in findings:
            records.append({
                "rule_name": finding.rule_name,
                "message": finding.message,
                "severity": finding.severity,
                "column": finding.column,
                "affected_rows": ", ".join(
                    str(row) for row in finding.affected_rows
                ),
                "issue_count": finding.issue_count
            })

        return pd.DataFrame(
            records,
            columns=self.FINDING_COLUMNS
        )

    def suggestions_to_dataframe(
        self,
        suggestions: list[CorrectionSuggestion]
    ) -> pd.DataFrame:
        """Convert correction suggestions into a DataFrame."""

        records = []

        for suggestion in suggestions:
            records.append({
                "suggestion_id": suggestion.suggestion_id,
                "rule_name": suggestion.rule_name,
                "column": suggestion.column,
                "row_index": suggestion.row_index,
                "original_value": suggestion.original_value,
                "suggested_value": suggestion.suggested_value,
                "explanation": suggestion.explanation,
                "status": suggestion.status
            })

        return pd.DataFrame(
            records,
            columns=self.SUGGESTION_COLUMNS
        )

    @staticmethod
    def quality_score_to_dataframe(
        quality_score: dict
    ) -> pd.DataFrame:
        """Convert quality score results into a DataFrame."""

        records = [
            {
                "metric": "Overall quality score",
                "score": quality_score.get("overall_score")
            },
            {
                "metric": "Applicable validation rules",
                "score": quality_score.get("applicable_rules", 0)
            }
        ]

        for rule, score in quality_score.get(
            "rule_scores", {}
        ).items():
            records.append({
                "metric": rule,
                "score": score
            })

        return pd.DataFrame(records)

    @staticmethod
    def export_csv(dataframe: pd.DataFrame) -> bytes:
        """Export a DataFrame as CSV bytes."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        return dataframe.to_csv(index=False).encode("utf-8-sig")

    def export_excel(
        self,
        findings: list[ValidationFinding],
        suggestions: list[CorrectionSuggestion],
        quality_score: dict,
        reviewed_dataset: pd.DataFrame
    ) -> bytes:
        """Export all report sections into one Excel workbook."""

        if not isinstance(reviewed_dataset, pd.DataFrame):
            raise TypeError(
                "Reviewed dataset must be a pandas DataFrame."
            )

        output = BytesIO()

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            self.findings_to_dataframe(
                findings
            ).to_excel(
                writer,
                sheet_name="Validation Findings",
                index=False
            )

            self.suggestions_to_dataframe(
                suggestions
            ).to_excel(
                writer,
                sheet_name="Correction Suggestions",
                index=False
            )

            self.quality_score_to_dataframe(
                quality_score
            ).to_excel(
                writer,
                sheet_name="Quality Score",
                index=False
            )

            reviewed_dataset.to_excel(
                writer,
                sheet_name="Reviewed Dataset",
                index=False
            )

        output.seek(0)

        return output.getvalue()