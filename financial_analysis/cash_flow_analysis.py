def summarize_cash_flow(opening_cash, cash_inflows, cash_outflows):
    net_change = float(cash_inflows) - float(cash_outflows)
    closing = float(opening_cash) + net_change
    return {"opening_cash": round(float(opening_cash), 2),
            "cash_inflows": round(float(cash_inflows), 2),
            "cash_outflows": round(float(cash_outflows), 2),
            "net_change": round(net_change, 2),
            "closing_cash": round(closing, 2)}
