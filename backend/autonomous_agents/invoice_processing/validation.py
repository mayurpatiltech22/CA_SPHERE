import pandas as pd


REQUIRED_COLUMNS = [
    "invoice_number",
    "invoice_date",
    "vendor",
    "taxable_value",
    "gst_rate",
    "gst_amount",
    "total_amount"
]


def validate_invoice_data(df):

    df = df.copy()

    # Check required columns

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Remove extra spaces from text columns

    for column in ["invoice_number", "vendor"]:

        df[column] = df[column].fillna("").astype(str).str.strip()

    # Validate invoice numbers and vendor names

    if (df["invoice_number"] == "").any():

        raise ValueError(
            "Some invoices have missing invoice numbers."
        )

    if (df["vendor"] == "").any():

        raise ValueError(
            "Some invoices have missing vendor names."
        )

    # Validate dates

    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"],
        errors="coerce"
    )

    if df["invoice_date"].isna().any():

        raise ValueError(
            "Invalid or missing invoice dates found."
        )

    # Validate numeric fields

    numeric_columns = [
        "taxable_value",
        "gst_rate",
        "gst_amount",
        "total_amount"
    ]

    for column in numeric_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        if df[column].isna().any():

            raise ValueError(
                f"Invalid or missing values in {column}."
            )

    # Validate negative amounts

    if (
        df[
            ["taxable_value", "gst_amount", "total_amount"]
        ] < 0
    ).any().any():

        raise ValueError(
            "Negative invoice amounts are not supported in this version."
        )

    if (
        (df["gst_rate"] < 0) |
        (df["gst_rate"] > 100)
    ).any():

        raise ValueError(
            "GST rate must be between 0 and 100."
        )

    return df