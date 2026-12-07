
from pathlib import Path
from typing import BinaryIO

import pandas as pd


class DatasetLoader:
    """
    Load datasets from supported CSV and Excel files.

    The class checks file extensions, reads the file into a
    pandas DataFrame, and handles common file-loading errors.
    """

    SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}

    def validate_file(self, file: str | Path | BinaryIO) -> str:
        if isinstance(file, (str, Path)):
            file_name = Path(file).name
        else:
            file_name = getattr(file, "name", "")

        extension = Path(file_name).suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type: '{extension}'. "
                "Please upload a CSV or Excel file."
            )

        return extension

    def load_file(self, file: str | Path | BinaryIO) -> pd.DataFrame:
        extension = self.validate_file(file)

        try:
            # Reset uploaded file position before reading.
            if hasattr(file, "seek"):
                file.seek(0)

            if extension == ".csv":
                dataframe = pd.read_csv(file)
            else:
                dataframe = pd.read_excel(file, engine="openpyxl")

            if dataframe.empty:
                raise ValueError(
                    "The uploaded file contains no data."
                )

            return dataframe

        except pd.errors.EmptyDataError as error:
            raise ValueError(
                "The CSV file is empty or contains no readable data."
            ) from error

        except (pd.errors.ParserError, UnicodeDecodeError) as error:
            raise ValueError(
                "The file could not be read. Check its format and contents."
            ) from error

        except ImportError as error:
            raise RuntimeError(
                "A required library for reading this file is missing."
            ) from error
