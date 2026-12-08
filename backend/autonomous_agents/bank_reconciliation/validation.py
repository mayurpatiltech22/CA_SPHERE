import pandas as pd


REQUIRED_COLUMNS = ["date", "amount"]


def validate_transactions(df, file_type):

    df = df.copy()

    if df.empty:
        raise ValueError(f"{file_type} file is empty.")

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"{file_type} is missing columns: {missing_columns}"
        )

    if "reference" not in df.columns:
        df["reference"] = ""

    if "description" not in df.columns:
        df["description"] = ""

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    if df["date"].isna().any():
        raise ValueError(
            f"{file_type} contains invalid dates."
        )

    if df["amount"].isna().any():
        raise ValueError(
            f"{file_type} contains invalid amounts."
        )

    if (df["amount"] == 0).any():
        raise ValueError(
            f"{file_type} contains zero-value transactions."
        )

    df["reference"] = df["reference"].fillna("").astype(str)

    df["description"] = (
        df["description"].fillna("").astype(str)
    )

    return df