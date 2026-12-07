
import pandas as pd
import pytest

from src.dataset_profiler import DatasetProfiler


@pytest.fixture
def profiler():
    return DatasetProfiler()


@pytest.fixture
def sample_dataframe():
    return pd.DataFrame({
        "Name": ["John", "Mary", "Peter", "John"],
        "Age": [25, 30, None, 25],
        "Score": [80, 90, 75, 80],
        "District": ["Kampala", "Wakiso", "Gulu", "Kampala"]
    })


def test_profile_dataset_dimensions(profiler, sample_dataframe):
    result = profiler.profile(sample_dataframe)

    assert result["row_count"] == 4
    assert result["column_count"] == 4


def test_profile_duplicate_rows(profiler, sample_dataframe):
    result = profiler.profile(sample_dataframe)

    assert result["duplicate_rows"] == 1


def test_profile_missing_values(profiler, sample_dataframe):
    result = profiler.profile(sample_dataframe)

    columns = result["column_summary"].set_index("column")

    assert columns.loc["Age", "missing_count"] == 1
    assert columns.loc["Age", "missing_percentage"] == 25.0


def test_profile_unique_values(profiler, sample_dataframe):
    result = profiler.profile(sample_dataframe)

    columns = result["column_summary"].set_index("column")

    assert columns.loc["Name", "unique_values"] == 3
    assert columns.loc["District", "unique_values"] == 3


def test_profile_numeric_summary(profiler, sample_dataframe):
    result = profiler.profile(sample_dataframe)

    numeric_columns = result["numeric_summary"]["column"].tolist()

    assert "Age" in numeric_columns
    assert "Score" in numeric_columns
    assert "Name" not in numeric_columns


def test_reject_non_dataframe_input(profiler):
    with pytest.raises(TypeError, match="pandas DataFrame"):
        profiler.profile([1, 2, 3])
