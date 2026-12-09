from ..common import to_number

def summarize_ledger(df):
    work = df.copy()
    work["debit"] = to_number(work["debit"])
    work["credit"] = to_number(work["credit"])
    by_account = work.groupby("account", dropna=False).agg(
        debit_total=("debit", "sum"), credit_total=("credit", "sum"),
        entries=("account", "size")
    ).reset_index()
    by_account["net_debit"] = by_account["debit_total"] - by_account["credit_total"]
    return {
        "total_rows": int(len(work)),
        "total_debit": round(float(work["debit"].sum()), 2),
        "total_credit": round(float(work["credit"].sum()), 2),
        "difference": round(float(work["debit"].sum() - work["credit"].sum()), 2),
        "account_summary": by_account.to_dict(orient="records")
    }
