def confidence_band(score):
    if score >= 0.90:
        return "high"
    if score >= 0.70:
        return "medium"
    return "low"

def add_confidence_band(df):
    out = df.copy()
    out["confidence_band"] = out["confidence"].apply(confidence_band)
    return out
