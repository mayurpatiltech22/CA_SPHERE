def expense_summary(df):
    return {
        "total_rows": int(len(df)),
        "review_required": int(df["requires_review"].sum()),
        "by_category": df.groupby("suggested_category").size().to_dict()
    }
