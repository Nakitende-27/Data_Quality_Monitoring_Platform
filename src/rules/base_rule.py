
from abc import ABC, abstractmethod

import pandas as pd

from src.models import ValidationFinding
from src.validation_config import ValidationConfig


class ValidationRule(ABC):
    """
    Abstract parent class for all dataset validation rules.

    Every concrete validation rule must provide a name and
    implement the validate() method.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Return the name of the validation rule."""
        pass

    @abstractmethod
    def validate(
        self,
        dataframe: pd.DataFrame,
        config: ValidationConfig
    ) -> list[ValidationFinding]:
        """
        Examine a dataset and return detected validation findings.

        Each child class implements its own validation logic.
        """
        pass
