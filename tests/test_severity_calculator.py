
import pytest

from src.severity_calculator import SeverityCalculator


@pytest.fixture
def calculator():
    return SeverityCalculator()


def test_low_severity(calculator):
    assert calculator.calculate(1, 100) == "low"


def test_exactly_five_percent_is_medium(calculator):
    assert calculator.calculate(5, 100) == "medium"


def test_medium_severity(calculator):
    assert calculator.calculate(10, 100) == "medium"


def test_exactly_twenty_percent_is_high(calculator):
    assert calculator.calculate(20, 100) == "high"


def test_high_severity(calculator):
    assert calculator.calculate(30, 100) == "high"


def test_zero_issues(calculator):
    assert calculator.calculate(0, 100) == "low"


def test_zero_records(calculator):
    assert calculator.calculate(0, 0) == "low"


def test_negative_issue_count_raises_error(calculator):
    with pytest.raises(ValueError):
        calculator.calculate(-1, 100)


def test_negative_total_records_raises_error(calculator):
    with pytest.raises(ValueError):
        calculator.calculate(1, -100)


def test_issue_count_exceeding_total_raises_error(calculator):
    with pytest.raises(ValueError):
        calculator.calculate(101, 100)
