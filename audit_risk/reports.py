def audit_risk_summary(scored_findings):
    return {"total_findings": len(scored_findings),
            "high": sum(x["risk_level"] == "high" for x in scored_findings),
            "medium": sum(x["risk_level"] == "medium" for x in scored_findings),
            "findings": scored_findings}
