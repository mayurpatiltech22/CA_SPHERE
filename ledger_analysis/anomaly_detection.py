from ..common import to_number

def detect_ledger_anomalies(df, high_value_threshold=None):
    work = df.copy()
    work["debit"] = to_number(work["debit"])
    work["credit"] = to_number(work["credit"])
    amount = work[["debit", "credit"]].max(axis=1)
    threshold = high_value_threshold
    if threshold is None:
        threshold = float(amount.quantile(0.95)) if len(amount) else 0
    flagged = work[amount >= threshold].copy() if threshold > 0 else work.iloc[0:0].copy()
    flagged["flag_reason"] = f"Entry amount is at/above review threshold {threshold:.2f}"
    duplicate_cols = [c for c in ["voucher_no", "voucher_number", "document_no"] if c in work.columns]
    duplicates = work[work.duplicated(subset=duplicate_cols, keep=False)].copy() if duplicate_cols else work.iloc[0:0].copy()
    return {"high_value_threshold": round(float(threshold), 2),
            "high_value_entries": flagged.to_dict(orient="records"),
            "possible_duplicates": duplicates.to_dict(orient="records")}
