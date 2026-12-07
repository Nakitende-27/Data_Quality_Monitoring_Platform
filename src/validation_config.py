
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ValidationConfig:
    """
    Store user-defined settings for dataset validation.

    Users can enable or disable validation rules and specify
    acceptable values for particular columns.
    """

    SUPPORTED_RULES = {
        "missing_values",
        "duplicates",
        "data_types",
        "numeric_ranges",
        "categories",
        "dates"
    }

    enabled_rules: set[str] = field(
        default_factory=lambda: {
            "missing_values",
            "duplicates",
            "data_types",
            "numeric_ranges",
            "categories",
            "dates"
        }
    )

    # None means check for duplicate complete rows.
    # A list specifies columns to use when identifying duplicates.
    duplicate_subset: list[str] | None = None

    # Example: {"Age": (18, 100), "Household Size": (1, 30)}
    numeric_ranges: dict[str, tuple[float | None, float | None]] = (
        field(default_factory=dict)
    )

    # Example: {"District": ["Kampala", "Wakiso", "Gulu"]}
    allowed_categories: dict[str, list[Any]] = field(
        default_factory=dict
    )

    # Example: {"Age": "int64", "Household Income": "float64"}
    expected_types: dict[str, str] = field(
        default_factory=dict
    )

    # Example: {"Interview Date": "%Y-%m-%d"}
    date_formats: dict[str, str] = field(
        default_factory=dict
    )

    def __post_init__(self):
        """Check that the configuration contains valid settings."""

        unknown_rules = self.enabled_rules - self.SUPPORTED_RULES

        if unknown_rules:
            raise ValueError(
                f"Unsupported validation rules: {unknown_rules}"
            )

        for column, (minimum, maximum) in self.numeric_ranges.items():
            if (
                minimum is not None
                and maximum is not None
                and minimum > maximum
            ):
                raise ValueError(
                    f"Minimum value cannot exceed maximum "
                    f"for column '{column}'."
                )

    def is_rule_enabled(self, rule_name: str) -> bool:
        """
        Check whether a particular validation rule is enabled.
        """
        return rule_name in self.enabled_rules

    def get_numeric_range(
        self, column: str
    ) -> tuple[float | None, float | None] | None:
        """
        Retrieve the configured numeric range for a column.
        """
        return self.numeric_ranges.get(column)

    def get_allowed_categories(self, column: str) -> list[Any]:
        """
        Retrieve the allowed categories for a column.
        """
        return self.allowed_categories.get(column, [])
