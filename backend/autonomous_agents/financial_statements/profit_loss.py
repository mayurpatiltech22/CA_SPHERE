import pandas as pd


def generate_profit_loss(df):

    income = df[
        df["account_type"] == "income"
    ].copy()

    expenses = df[
        df["account_type"] == "expense"
    ].copy()

    income["amount"] = (
        income["adjusted_credit"]
        - income["adjusted_debit"]
    )

    expenses["amount"] = (
        expenses["adjusted_debit"]
        - expenses["adjusted_credit"]
    )

    total_revenue = float(income["amount"].sum())

    total_expenses = float(expenses["amount"].sum())

    net_profit = total_revenue - total_expenses

    income_report = income[
        ["account_code", "account_name", "amount"]
    ].copy()

    expenses_report = expenses[
        ["account_code", "account_name", "amount"]
    ].copy()

    return {
        "income": income_report,
        "expenses": expenses_report,
        "total_revenue": round(total_revenue, 2),
        "total_expenses": round(total_expenses, 2),
        "net_profit": round(net_profit, 2)
    }