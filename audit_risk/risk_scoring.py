def score_findings(findings):
    scored = []
    for item in findings:
        risk = item.get("risk", "")
        score = 75 if risk == "high_value_entry" else 45
        scored.append({**item, "risk_score": score,
                       "risk_level": "high" if score >= 70 else "medium"})
    return scored
