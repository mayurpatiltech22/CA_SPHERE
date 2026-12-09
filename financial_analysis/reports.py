def financial_analysis_report(ratios, trends=None, cash_flow=None):
    return {"ratios": ratios, "trends": trends or [], "cash_flow": cash_flow or {},
            "disclaimer": "Analytical indicators only; review source data and accounting context."}
