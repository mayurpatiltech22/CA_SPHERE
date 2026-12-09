def detect_duplicates(df):
    candidates = [c for c in ("voucher_no", "voucher_number", "document_no", "invoice_number") if c in df.columns]
    if not candidates:
        return []
    return df[df.duplicated(subset=candidates, keep=False)].to_dict(orient="records")
