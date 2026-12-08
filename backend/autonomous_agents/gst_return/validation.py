import pandas as pd


SALES_REQUIRED_COLUMNS = [
    "invoice_number",
    "invoice_date",
    "customer_gstin",
    "place_of_supply",
    "taxable_value",
    "gst_rate"
]


PURCHASE_REQUIRED_COLUMNS = [
    "invoice_number",
    "invoice_date",
    "supplier_gstin",
    "place_of_supply",
    "taxable_value",
    "gst_rate",
    "itc_eligible"
]


def validate_gst_register(df, register_type):

    df = df.copy()

    df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in df.columns
    ]

    if register_type == "sales":
        required_columns = SALES_REQUIRED_COLUMNS

    elif register_type == "purchase":
        required_columns = PURCHASE_REQUIRED_COLUMNS

    else:
        raise ValueError("Invalid register type.")

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # Validate invoice numbers

    df["invoice_number"] = (
        df["invoice_number"].fillna("").astype(str).str.strip()
    )

    if (df["invoice_number"] == "").any():
        raise ValueError("Invoice numbers cannot be empty.")

    # Validate dates

    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"],
        errors="coerce"
    )

    if df["invoice_date"].isna().any():
        raise ValueError("Invalid invoice dates found.")

    # Validate GSTIN

    gstin_column = (
        "customer_gstin"
        if register_type == "sales"
        else "supplier_gstin"
    )

    df[gstin_column] = (
        df[gstin_column].fillna("").astype(str).str.strip().str.upper()
    )

    # Validate numeric fields

    for column in ["taxable_value", "gst_rate"]:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        if df[column].isna().any():
            raise ValueError(
                f"Invalid values found in {column}."
            )

    if (df["taxable_value"] < 0).any():
        raise ValueError("Negative taxable values are not supported.")

    if (
        (df["gst_rate"] < 0) |
        (df["gst_rate"] > 100)
    ).any():
        raise ValueError("Invalid GST rate.")

    # Validate state codes

    df["place_of_supply"] = (
        df["place_of_supply"].fillna("").astype(str).str.strip()
    )

    if (df["place_of_supply"] == "").any():
        raise ValueError("Place of supply cannot be empty.")

    # Validate ITC eligibility

    if register_type == "purchase":

        df["itc_eligible"] = (
            df["itc_eligible"]
            .astype(str)
            .str.strip()
            .str.lower()
        )

        valid_values = ["true", "false", "1", "0", "yes", "no"]

        if not df["itc_eligible"].isin(valid_values).all():
            raise ValueError(
                "ITC eligibility must be True/False or Yes/No."
            )

        df["itc_eligible"] = df["itc_eligible"].isin(
            ["true", "1", "yes"]
        )

    return df