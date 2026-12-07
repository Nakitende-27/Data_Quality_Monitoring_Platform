import pandas as pd
from difflib import get_close_matches

from src.models import (
    ValidationFinding,
    CorrectionSuggestion
)
from src.validation_config import ValidationConfig


class RecommendationEngine:
    """Generate reliable correction suggestions from validation findings."""

    def generate(
        self,
        dataframe: pd.DataFrame,
        findings: list[ValidationFinding],
        config: ValidationConfig
    ) -> list[CorrectionSuggestion]:
        """Generate correction suggestions where reliable replacements exist."""

        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        if not isinstance(config, ValidationConfig):
            raise TypeError(
                "Configuration must be a ValidationConfig object."
            )

        suggestions = []

        for finding in findings:

            if finding.rule_name == "missing_values":
                suggestions.extend(
                    self._suggest_missing_values(dataframe, finding)
                )

            elif finding.rule_name == "categories":
                suggestions.extend(
                    self._suggest_category_corrections(
                        dataframe, finding, config
                    )
                )

            elif finding.rule_name == "data_types":
                suggestions.extend(
                    self._suggest_data_type_corrections(
                        dataframe, finding, config
                    )
                )

        return suggestions

    def _suggest_missing_values(
        self,
        dataframe: pd.DataFrame,
        finding: ValidationFinding
    ) -> list[CorrectionSuggestion]:
        """Suggest median or mode replacements for missing values."""

        if finding.column is None:
            return []

        if finding.column not in dataframe.columns:
            return []

        column = dataframe[finding.column]
        valid_values = column.dropna()

        if valid_values.empty:
            return []

        if pd.api.types.is_numeric_dtype(column):
            suggested_value = valid_values.median()

            if pd.isna(suggested_value):
                return []

            explanation = (
                "Suggested the median of the available numerical "
                "values in this column."
            )

        else:
            modes = valid_values.mode()

            if modes.empty or len(modes) > 1:
                return []

            suggested_value = modes.iloc[0]

            explanation = (
                "Suggested the most frequent value in this column."
            )

        suggestions = []

        for row_index in finding.affected_rows:

            if not isinstance(row_index, int):
                continue

            if not 0 <= row_index < len(dataframe):
                continue

            original_value = dataframe.iloc[
                row_index
            ][finding.column]

            if not pd.isna(original_value):
                continue

            suggestions.append(
                CorrectionSuggestion(
                    column=finding.column,
                    row_index=row_index,
                    original_value=original_value,
                    suggested_value=suggested_value,
                    explanation=explanation,
                    rule_name=finding.rule_name
                )
            )

        return suggestions

    def _suggest_category_corrections(
        self,
        dataframe: pd.DataFrame,
        finding: ValidationFinding,
        config: ValidationConfig
    ) -> list[CorrectionSuggestion]:
        """Suggest corrections for clear category spelling errors."""

        if finding.column is None:
            return []

        if finding.column not in dataframe.columns:
            return []

        allowed_categories = config.get_allowed_categories(
            finding.column
        )

        if not allowed_categories:
            return []

        suggestions = []

        for row_index in finding.affected_rows:

            if not isinstance(row_index, int):
                continue

            if not 0 <= row_index < len(dataframe):
                continue

            original_value = dataframe.iloc[
                row_index
            ][finding.column]

            if pd.isna(original_value):
                continue

            matches = get_close_matches(
                str(original_value),
                [str(value) for value in allowed_categories],
                n=2,
                cutoff=0.85
            )

            if len(matches) != 1:
                continue

            matched_value = matches[0]

            suggested_value = next(
                value for value in allowed_categories
                if str(value) == matched_value
            )

            suggestions.append(
                CorrectionSuggestion(
                    column=finding.column,
                    row_index=row_index,
                    original_value=original_value,
                    suggested_value=suggested_value,
                    explanation=(
                        "Suggested the closest matching allowed "
                        "category."
                    ),
                    rule_name=finding.rule_name
                )
            )

        return suggestions

    def _suggest_data_type_corrections(
        self,
        dataframe: pd.DataFrame,
        finding: ValidationFinding,
        config: ValidationConfig
    ) -> list[CorrectionSuggestion]:
        """Suggest safe conversions to configured data types."""

        if finding.column is None:
            return []

        if finding.column not in dataframe.columns:
            return []

        expected_type = config.expected_types.get(
            finding.column
        )

        if expected_type is None:
            return []

        expected_type = expected_type.lower().strip()

        suggestions = []

        for row_index in finding.affected_rows:

            if not isinstance(row_index, int):
                continue

            if not 0 <= row_index < len(dataframe):
                continue

            original_value = dataframe.iloc[
                row_index
            ][finding.column]

            if pd.isna(original_value):
                continue

            suggested_value = self._convert_value(
                original_value,
                expected_type
            )

            if suggested_value is None:
                continue

            suggestions.append(
                CorrectionSuggestion(
                    column=finding.column,
                    row_index=row_index,
                    original_value=original_value,
                    suggested_value=suggested_value,
                    explanation=(
                        f"Suggested converting this value to "
                        f"the configured '{expected_type}' data type."
                    ),
                    rule_name=finding.rule_name
                )
            )

        return suggestions

    @staticmethod
    def _convert_value(value, expected_type: str):
        """Convert a value only when the conversion is safe."""

        try:

            if expected_type in {"integer", "int"}:
                numeric_value = float(value)

                if not pd.notna(numeric_value):
                    return None

                if not numeric_value.is_integer():
                    return None

                return int(numeric_value)

            if expected_type in {"float", "numeric"}:
                numeric_value = float(value)

                if not pd.notna(numeric_value):
                    return None

                return numeric_value

            if expected_type in {"boolean", "bool"}:

                if isinstance(value, bool):
                    return value

                if isinstance(value, str):
                    normalized_value = value.strip().lower()

                    if normalized_value == "true":
                        return True

                    if normalized_value == "false":
                        return False

                return None

            if expected_type in {"date", "datetime"}:
                converted_value = pd.to_datetime(
                    value,
                    errors="coerce"
                )

                if pd.isna(converted_value):
                    return None

                return converted_value

            if expected_type in {"string", "str"}:
                if isinstance(value, str):
                    return None

                return str(value)

        except (ValueError, TypeError, OverflowError):
            return None

        return None


def test_suggests_integer_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "age": ["25"]
    })

    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid integer value.",
            severity="high",
            column="age",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == 25
    assert suggestions[0].original_value == "25"
    assert suggestions[0].status == "pending"


def test_suggests_float_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "income": ["2500.75"]
    })

    config = ValidationConfig(
        expected_types={"income": "float"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid float value.",
            severity="high",
            column="income",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == 2500.75


def test_suggests_boolean_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "verified": ["TRUE"]
    })

    config = ValidationConfig(
        expected_types={"verified": "boolean"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid boolean value.",
            severity="high",
            column="verified",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value is True


def test_suggests_datetime_conversion(recommendation_engine):
    dataframe = pd.DataFrame({
        "registration_date": ["2026-12-07"]
    })

    config = ValidationConfig(
        expected_types={"registration_date": "datetime"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid datetime value.",
            severity="high",
            column="registration_date",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert len(suggestions) == 1
    assert suggestions[0].suggested_value == pd.Timestamp(
        "2026-12-07"
    )


def test_does_not_suggest_lossy_integer_conversion(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "age": ["25.7"]
    })

    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid integer value.",
            severity="high",
            column="age",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert suggestions == []


def test_does_not_suggest_invalid_numeric_conversion(
    recommendation_engine
):
    dataframe = pd.DataFrame({
        "age": ["twenty"]
    })

    config = ValidationConfig(
        expected_types={"age": "integer"}
    )

    findings = [
        ValidationFinding(
            rule_name="data_types",
            message="Invalid integer value.",
            severity="high",
            column="age",
            affected_rows=[0]
        )
    ]

    suggestions = recommendation_engine.generate(
        dataframe, findings, config
    )

    assert suggestions == []
