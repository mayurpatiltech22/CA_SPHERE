from ..common import missing_columns, to_number

REQUIRED = ["account", "debit", "credit"]

def validate_ledger(df):
    missing = missing_columns(df, REQUIRED)
    if missing:
        return {"valid": False, "errors": [f"Missing required column: {c}" for c in missing]}
    errors = []
    if df["account"].isna().any():
        errors.append("Some rows have a blank account.")
    for col in ("debit", "credit"):
        converted = __import__("pandas").to_numeric(df[col], errors="coerce")
        if converted.isna().any():
            errors.append(f"Column '{col}' contains blank or non-numeric values.")
    if (to_number(df["debit"]) < 0).any() or (to_number(df["credit"]) < 0).any():
        errors.append("Negative debit/credit values found; review sign convention.")
    return {"valid": not errors, "errors": errors}
