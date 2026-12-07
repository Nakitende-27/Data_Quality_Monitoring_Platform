
class SeverityCalculator:
    """Classify validation findings based on the proportion of affected records."""

    def calculate(
        self,
        issue_count: int,
        total_records: int
    ) -> str:
        """Return severity based on the percentage of affected records."""

        if issue_count < 0 or total_records < 0:
            raise ValueError("Counts cannot be negative.")

        if issue_count > total_records:
            raise ValueError(
                "Issue count cannot exceed the total number of records."
            )

        if total_records == 0:
            return "low"

        issue_rate = (issue_count / total_records) * 100

        if issue_rate < 5:
            return "low"

        elif issue_rate < 20:
            return "medium"

        return "high"
