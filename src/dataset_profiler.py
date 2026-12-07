import pandas as pd

class DatasetProfiler:
    """
    Generate a profile describing the structure and quality
    of a pandas DataFrame.
    """

    def profile(self, dataframe: pd.DataFrame) -> dict:
        if not isinstance(dataframe, pd.DataFrame):
            raise TypeError("Input must be a pandas DataFrame.")

        row_count, column_count = dataframe.shape

        # Summarise each column.
        column_summary = pd.DataFrame({
            "column": dataframe.columns,
            "data_type": dataframe.dtypes.astype(str).values,
            "missing_count": dataframe.isna().sum().values,
            "missing_percentage": (
                dataframe.isna().mean().values * 100
            ).round(2),
            "unique_values": (
                dataframe.nunique(dropna=True).values
            )
        })

        # Identify numeric columns and calculate descriptive statistics.
        numeric_columns = dataframe.select_dtypes(
            include="number"
        )

        if not numeric_columns.empty:
            numeric_summary = (
                numeric_columns.describe()
                .transpose()
                .reset_index()
                .rename(columns={"index": "column"})
            )
        else:
            numeric_summary = pd.DataFrame()

        # Count complete duplicate records.
        duplicate_rows = int(dataframe.duplicated().sum())

        return {
            "row_count": row_count,
            "column_count": column_count,
            "duplicate_rows": duplicate_rows,
            "column_summary": column_summary,
            "numeric_summary": numeric_summary
        }
