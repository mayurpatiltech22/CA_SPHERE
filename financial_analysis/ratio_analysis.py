def safe_divide(a, b):
    return None if float(b) == 0 else round(float(a) / float(b), 4)

def calculate_ratios(data):
    """data keys: current_assets, current_liabilities, inventory, total_debt,
    equity, revenue, gross_profit, net_profit, total_assets."""
    current_assets = float(data.get("current_assets", 0))
    current_liabilities = float(data.get("current_liabilities", 0))
    inventory = float(data.get("inventory", 0))
    return {
        "current_ratio": safe_divide(current_assets, current_liabilities),
        "quick_ratio": safe_divide(current_assets - inventory, current_liabilities),
        "debt_to_equity": safe_divide(data.get("total_debt", 0), data.get("equity", 0)),
        "gross_profit_margin": safe_divide(data.get("gross_profit", 0), data.get("revenue", 0)),
        "net_profit_margin": safe_divide(data.get("net_profit", 0), data.get("revenue", 0)),
        "return_on_assets": safe_divide(data.get("net_profit", 0), data.get("total_assets", 0))
    }
