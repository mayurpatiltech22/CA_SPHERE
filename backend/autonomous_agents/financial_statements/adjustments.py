import pandas as pd


def load_adjustments(file_path):

    if file_path.lower().endswith(".csv"):
        df = pd.read_csv(file_path)

    elif file_path.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Unsupported adjustment file format.")

    df.columns = df.columns.str.strip().str.lower()

    return df


def apply_adjustments(trial_balance, adjustments=None):

    result = trial_balance.copy()

    result["adjustment_debit"] = 0.0
    result["adjustment_credit"] = 0.0

    if adjustments is None or adjustments.empty:

        result["adjusted_debit"] = result["debit"]
        result["adjusted_credit"] = result["credit"]

        return result

    required = [
        "account_code",
        "debit_adjustment",
        "credit_adjustment",
        "description"
    ]

    missing = [
        col for col in required
        if col not in adjustments.columns
    ]

    if missing:
        raise ValueError(
            f"Missing adjustment columns: {missing}"
        )

    adjustments = adjustments.copy()

    adjustments["account_code"] = (
        adjustments["account_code"]
        .astype(str)
        .str.strip()
    )

    for col in ["debit_adjustment", "credit_adjustment"]:

        adjustments[col] = pd.to_numeric(
            adjustments[col],
            errors="coerce"
        )

        if adjustments[col].isnull().any():
            raise ValueError(
                f"Invalid values in {col}."
            )

        if (adjustments[col] < 0).any():
            raise ValueError(
                f"{col} cannot contain negative values."
            )

    if (
        (
            adjustments["debit_adjustment"]
            > 0
        )
        &
        (
            adjustments["credit_adjustment"]
            > 0
        )
    ).any():

        raise ValueError(
            "An adjustment row cannot have both debit and credit amounts."
        )

    if not set(adjustments["account_code"]).issubset(
        set(result["account_code"])
    ):

        raise ValueError(
            "Adjustment contains account codes not present in Trial Balance."
        )

    total_debit = adjustments["debit_adjustment"].sum()

    total_credit = adjustments["credit_adjustment"].sum()

    if abs(total_debit - total_credit) >= 0.01:

        raise ValueError(
            "Adjustments are not balanced. Total debit adjustments "
            "must equal total credit adjustments."
        )

    grouped = adjustments.groupby("account_code").agg(
        adjustment_debit=(
            "debit_adjustment",
            "sum"
        ),
        adjustment_credit=(
            "credit_adjustment",
            "sum"
        )
    ).reset_index()

    result = result.drop(
        columns=[
            "adjustment_debit",
            "adjustment_credit"
        ]
    ).merge(
        grouped,
        on="account_code",
        how="left"
    )

    result["adjustment_debit"] = (
        result["adjustment_debit"].fillna(0)
    )

    result["adjustment_credit"] = (
        result["adjustment_credit"].fillna(0)
    )

    # Calculate adjusted net balances.
    result["net_balance"] = (
        result["debit"]
        - result["credit"]
        + result["adjustment_debit"]
        - result["adjustment_credit"]
    )

    result["adjusted_debit"] = result["net_balance"].clip(lower=0)

    result["adjusted_credit"] = (-result["net_balance"]).clip(lower=0)

    result.drop(columns=["net_balance"], inplace=True)

    return result