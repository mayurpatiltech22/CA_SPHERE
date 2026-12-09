from ..common import to_number

def detect_risk_indicators(df):
    findings = []
    for col in ("debit", "credit"):
        if col in df.columns:
            values = to_number(df[col])
            threshold = float(values.quantile(0.95)) if len(values) else 0
            for idx in df.index[values >= threshold] if threshold > 0 else []:
                findings.append({"row": int(idx), "risk": "high_value_entry",
                                 "field": col, "amount": float(values.loc[idx])})
    narration = next((c for c in ("narration", "description", "particulars") if c in df.columns), None)
    if narration:
        terms = ("manual", "round off", "urgent", "miscellaneous", "adjustment")
        for idx, value in df[narration].fillna("").items():
            if any(t in str(value).lower() for t in terms):
                findings.append({"row": int(idx), "risk": "narration_review",
                                 "field": narration, "observation": str(value)})
    return findings
