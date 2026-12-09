import pandas as pd

def compare_periods(df, period_column="period", value_column="value"):
    if period_column not in df.columns or value_column not in df.columns:
        raise ValueError(f"Required columns: {period_column}, {value_column}")
    work = df.copy()
    work[value_column] = pd.to_numeric(work[value_column], errors="coerce").fillna(0)
    result = work.groupby(period_column)[value_column].sum().reset_index().sort_values(period_column)
    result["change"] = result[value_column].diff()
    result["change_percent"] = result[value_column].pct_change().replace([float("inf"), -float("inf")], None) * 100
    return result.fillna("").to_dict(orient="records")
