import pandas as pd

def reconcile_purchase_with_gstr2b(purchase_df, gstr2b_df, tolerance=1.0):
    """Match using GSTIN + invoice number; amount differences are flagged."""
    required = ["gstin", "invoice_number", "taxable_value"]
    for label, frame in [("purchase register", purchase_df), ("GSTR-2B", gstr2b_df)]:
        missing = [c for c in required if c not in frame.columns]
        if missing:
            raise ValueError(f"{label} missing columns: {missing}")
    left, right = purchase_df.copy(), gstr2b_df.copy()
    for frame in (left, right):
        frame["gstin"] = frame["gstin"].astype(str).str.upper().str.strip()
        frame["invoice_number"] = frame["invoice_number"].astype(str).str.upper().str.strip()
        frame["taxable_value"] = pd.to_numeric(frame["taxable_value"], errors="coerce")
    merged = left.merge(right, on=["gstin", "invoice_number"], how="outer",
                        suffixes=("_books", "_2b"), indicator=True)
    merged["exception"] = merged["_merge"].map({
        "left_only": "missing_in_gstr2b", "right_only": "missing_in_books", "both": "matched"
    })
    both = merged["_merge"] == "both"
    delta = (merged["taxable_value_books"] - merged["taxable_value_2b"]).abs()
    merged.loc[both & (delta > tolerance), "exception"] = "taxable_value_mismatch"
    return merged.drop(columns=["_merge"])
