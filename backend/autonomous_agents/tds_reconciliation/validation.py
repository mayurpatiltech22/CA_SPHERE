import pandas as pd


REQUIRED_COLUMNS = [
    "pan",
    "section",
    "financial_year",
    "quarter",
    "transaction_date",
    "payment_amount",
    "tds_amount"
]


def validate_tds_data(df, file_type):

    df = df.copy()

    df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in df.columns
    ]

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"{file_type} is missing columns: {missing_columns}"
        )

    # Validate PAN

    df["pan"] = (
        df["pan"].fillna("").astype(str).str.strip().str.upper()
    )

    if (df["pan"] == "").any():

        raise ValueError("PAN cannot be empty.")

    # Validate section

    df["section"] = (
        df["section"].fillna("").astype(str).str.strip().str.upper()
    )

    if (df["section"] == "").any():

        raise ValueError("TDS section cannot be empty.")

    # Validate financial year

    df["financial_year"] = (
        df["financial_year"].fillna("").astype(str).str.strip()
    )

    if (df["financial_year"] == "").any():

        raise ValueError("Financial year cannot be empty.")

    # Validate quarter

    df["quarter"] = (
        df["quarter"].fillna("").astype(str).str.strip().str.upper()
    )

    if not df["quarter"].isin(
        ["Q1", "Q2", "Q3", "Q4"]
    ).all():

        raise ValueError("Invalid TDS quarter.")

    # Validate transaction dates

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"],
        errors="coerce"
    )

    if df["transaction_date"].isna().any():

        raise ValueError("Invalid transaction dates found.")

    # Validate numeric columns

    for column in ["payment_amount", "tds_amount"]:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        if df[column].isna().any():

            raise ValueError(
                f"Invalid values in {column}."
            )

        if (df[column] < 0).any():

            raise ValueError(
                f"Negative values are not allowed in {column}."
            )

    return df