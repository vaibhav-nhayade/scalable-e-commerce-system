from pathlib import Path

import pandas as pd


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove exact duplicate rows and return a cleaned copy.
    """
    cleaned_df = df.copy()

    cleaned_df = cleaned_df.drop_duplicates()

    return cleaned_df


def convert_datetime_columns(
    df: pd.DataFrame,
    columns: list[str]
) -> pd.DataFrame:
    """
    Convert specified columns into datetime format.
    """
    cleaned_df = df.copy()

    for column in columns:
        if column in cleaned_df.columns:
            cleaned_df[column] = pd.to_datetime(
                cleaned_df[column],
                errors="coerce"
            )

    return cleaned_df


def save_processed_dataset(
    df: pd.DataFrame,
    output_path: str | Path
) -> None:
    """
    Save a processed DataFrame as a CSV file.
    """
    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(output_path, index=False)