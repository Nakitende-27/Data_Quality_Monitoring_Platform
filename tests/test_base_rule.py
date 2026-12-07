
import pandas as pd
import pytest

from src.rules.base_rule import ValidationRule
from src.models import ValidationFinding
from src.validation_config import ValidationConfig


def test_abstract_rule_cannot_be_instantiated():
    with pytest.raises(TypeError):
        ValidationRule()


def test_concrete_rule_can_inherit_from_base_class():

    class SampleRule(ValidationRule):

        @property
        def name(self):
            return "SampleRule"

        def validate(self, dataframe, config):
            return []

    rule = SampleRule()

    assert isinstance(rule, ValidationRule)
    assert rule.name == "SampleRule"


def test_concrete_rule_must_implement_validate():

    class IncompleteRule(ValidationRule):

        @property
        def name(self):
            return "IncompleteRule"

    with pytest.raises(TypeError):
        IncompleteRule()


def test_validate_returns_findings():

    class SampleRule(ValidationRule):

        @property
        def name(self):
            return "SampleRule"

        def validate(self, dataframe, config):
            return [
                ValidationFinding(
                    rule_name=self.name,
                    message="Test finding",
                    severity="Low",
                    column="Age",
                    affected_rows=[1]
                )
            ]

    rule = SampleRule()
    dataframe = pd.DataFrame({"Age": [20, 25]})
    config = ValidationConfig()

    findings = rule.validate(dataframe, config)

    assert len(findings) == 1
    assert findings[0].rule_name == "SampleRule"
    assert findings[0].affected_rows == [1]
