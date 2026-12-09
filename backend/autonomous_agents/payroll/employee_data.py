import pandas as pd


REQUIRED_COLUMNS = [
    "employee_id",
    "employee_name",
    "department",
    "designation",
    "basic_salary",
    "hra",
    "allowances",
    "pf_applicable",
    "pf_rate_percent",
    "professional_tax",
    "tds"
]


def load_employee_data(file_path):

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)

    elif file_path.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported file format.")

    df.columns = df.columns.str.strip().str.lower()

    return df


def validate_employee_data(df):

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("Employee file is empty.")

    if df["employee_id"].isnull().any():
        raise ValueError("Employee ID cannot be empty.")

    if df["employee_id"].duplicated().any():
        raise ValueError("Duplicate Employee IDs found.")

    if df["employee_name"].isnull().any():
        raise ValueError("Employee name cannot be empty.")

    numeric_columns = [
        "basic_salary",
        "hra",
        "allowances",
        "pf_rate_percent",
        "professional_tax",
        "tds"
    ]

    for col in numeric_columns:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        if df[col].isnull().any():
            raise ValueError(
                f"Invalid numeric values in {col}"
            )

        if (df[col] < 0).any():
            raise ValueError(
                f"{col} cannot contain negative values."
            )

    if (df["pf_rate_percent"] > 100).any():
        raise ValueError("PF rate cannot exceed 100%.")

    df["pf_applicable"] = (
        df["pf_applicable"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    valid_values = ["yes", "no", "true", "false", "1", "0"]

    if not df["pf_applicable"].isin(valid_values).all():
        raise ValueError(
            "PF Applicable must contain Yes/No or True/False."
        )

    df["pf_applicable"] = df["pf_applicable"].isin(
        ["yes", "true", "1"]
    )

    return df