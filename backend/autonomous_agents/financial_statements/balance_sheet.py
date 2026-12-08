import pandas as pd


def generate_balance_sheet(df, net_profit):

    assets = df[
        df["account_type"] == "asset"
    ].copy()

    liabilities = df[
        df["account_type"] == "liability"
    ].copy()

    equity = df[
        df["account_type"] == "equity"
    ].copy()

    assets["amount"] = (
        assets["adjusted_debit"]
        - assets["adjusted_credit"]
    )

    liabilities["amount"] = (
        liabilities["adjusted_credit"]
        - liabilities["adjusted_debit"]
    )

    equity["amount"] = (
        equity["adjusted_credit"]
        - equity["adjusted_debit"]
    )

    total_assets = float(assets["amount"].sum())

    total_liabilities = float(liabilities["amount"].sum())

    existing_equity = float(equity["amount"].sum())

    total_equity = existing_equity + net_profit

    total_liabilities_equity = (
        total_liabilities + total_equity
    )

    difference = total_assets - total_liabilities_equity

    assets_report = assets[
        ["account_code", "account_name", "amount"]
    ].copy()

    liabilities_report = liabilities[
        ["account_code", "account_name", "amount"]
    ].copy()

    equity_report = equity[
        ["account_code", "account_name", "amount"]
    ].copy()

    profit_row = pd.DataFrame([{
        "account_code": "CURRENT_PERIOD",
        "account_name": "Current Period Profit / Loss",
        "amount": net_profit
    }])

    equity_report = pd.concat(
        [equity_report, profit_row],
        ignore_index=True
    )

    return {
        "assets": assets_report,
        "liabilities": liabilities_report,
        "equity": equity_report,
        "total_assets": round(total_assets, 2),
        "total_liabilities": round(total_liabilities, 2),
        "total_equity": round(total_equity, 2),
        "total_liabilities_equity": round(
            total_liabilities_equity, 2
        ),
        "difference": round(difference, 2),
        "is_balanced": abs(difference) < 0.01
    }