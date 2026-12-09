import pandas as pd

def build_ledger_report(summary, anomalies):
    return pd.DataFrame([
        {"metric": "Total rows", "value": summary["total_rows"]},
        {"metric": "Total debit", "value": summary["total_debit"]},
        {"metric": "Total credit", "value": summary["total_credit"]},
        {"metric": "Debit-credit difference", "value": summary["difference"]},
        {"metric": "High value entries", "value": len(anomalies["high_value_entries"])},
        {"metric": "Possible duplicates", "value": len(anomalies["possible_duplicates"])}
    ])
