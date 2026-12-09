def summarize_exceptions(reconciled):
    counts = reconciled["exception"].value_counts().to_dict()
    return {"total_records": int(len(reconciled)), "exception_counts": counts,
            "requires_review": int((reconciled["exception"] != "matched").sum())}
