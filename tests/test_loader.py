
import pandas as pd
import pytest

from src.dataset_loader import DatasetLoader


@pytest.fixture
def loader():
    return DatasetLoader()


def test_load_csv(loader, tmp_path):
    data = {
        "Name": ["John", "Mary", "Peter"],
        "Age": [25, 30, 28]
    }

    dataframe = pd.DataFrame(data)
    file_path = tmp_path / "sample.csv"
    dataframe.to_csv(file_path, index=False)

    result = loader.load_file(file_path)

    assert result.shape == (3, 2)
    assert list(result.columns) == ["Name", "Age"]


def test_load_excel(loader, tmp_path):
    data = {
        "Name": ["John", "Mary"],
        "Score": [80, 90]
    }

    dataframe = pd.DataFrame(data)
    file_path = tmp_path / "sample.xlsx"
    dataframe.to_excel(file_path, index=False)

    result = loader.load_file(file_path)

    assert result.shape == (2, 2)


def test_reject_unsupported_file(loader, tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Sample data")

    with pytest.raises(ValueError, match="Unsupported file type"):
        loader.load_file(file_path)


def test_reject_empty_csv(loader, tmp_path):
    file_path = tmp_path / "empty.csv"
    file_path.write_text("")

    with pytest.raises(ValueError, match="empty"):
        loader.load_file(file_path)


def test_validate_file_extension(loader):
    assert loader.validate_file("sample.csv") == ".csv"
    assert loader.validate_file("sample.xlsx") == ".xlsx"
    assert loader.validate_file("sample.xls") == ".xls"
