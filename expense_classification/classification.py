from .ai_engine import classify_description

def classify_expenses(df, description_column="description"):
    if description_column not in df.columns:
        raise ValueError(f"Required column '{description_column}' was not found.")
    results = df[description_column].apply(classify_description)
    out = df.copy()
    out["suggested_category"] = results.apply(lambda x: x["category"])
    out["confidence"] = results.apply(lambda x: x["confidence"])
    out["classification_method"] = results.apply(lambda x: x["method"])
    out["requires_review"] = out["confidence"] < 0.70
    return out
