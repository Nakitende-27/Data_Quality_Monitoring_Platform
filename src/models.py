from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

@dataclass
class ValidationFinding:
    """
    Represent a data quality issue detected during validation.
    """

    rule_name: str
    message: str
    severity: str
    column: str | None = None
    affected_rows: list[int] = field(default_factory=list)

    @property
    def issue_count(self) -> int:
        """Return the number of affected rows."""
        return len(self.affected_rows)


@dataclass
class CorrectionSuggestion:
    """
    Represent a proposed correction to a data quality issue.
    """

    column: str
    row_index: int
    original_value: Any
    suggested_value: Any
    explanation: str
    rule_name: str
    suggestion_id: str = field(
        default_factory=lambda: str(uuid4())
    )
    status: str = "pending"
