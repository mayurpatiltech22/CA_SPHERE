import pandas as pd


REQUIRED_COLUMNS = [
    "account_code",
    "account_name",
    "account_type",
    "debit",
    "credit"
]

VALID_ACCOUNT_TYPES = [
    "asset",
    "liability",
    "equity",
    "income",
    "expense"
]


def load_trial_balance(file_path):

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)

    elif file_path.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported file format.")

    df.columns = df.columns.str.strip().str.lower()

    return df


def validate_trial_balance(df):

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    if df.empty:
        raise ValueError("Trial Balance is empty.")

    if df[["account_code", "account_name", "account_type"]].isnull().any().any():
        raise ValueError("Account details cannot be empty.")

    df["account_code"] = df["account_code"].astype(str).str.strip()

    if df["account_code"].duplicated().any():
        raise ValueError("Duplicate account codes found.")

    df["account_type"] = (
        df["account_type"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    invalid_types = set(df["account_type"]) - set(VALID_ACCOUNT_TYPES)

    if invalid_types:
        raise ValueError(
            f"Invalid account types: {invalid_types}"
        )

    for col in ["debit", "credit"]:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

        if df[col].isnull().any():
            raise ValueError(
                f"Invalid numeric values in {col}."
            )

        if (df[col] < 0).any():
            raise ValueError(
                f"{col} cannot contain negative values."
            )

    if ((df["debit"] > 0) & (df["credit"] > 0)).any():
        raise ValueError(
            "An account cannot have both debit and credit balances."
        )

    return df


def check_trial_balance(df):

    total_debit = float(df["debit"].sum())

    total_credit = float(df["credit"].sum())

    difference = total_debit - total_credit

    return {
        "total_debit": round(total_debit, 2),
        "total_credit": round(total_credit, 2),
        "difference": round(difference, 2),
        "is_balanced": abs(difference) < 0.01
    }