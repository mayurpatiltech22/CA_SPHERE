from ..common import to_number

def calculate_gross_income(df, amount_column="amount", income_type_column="income_type"):
    if amount_column not in df.columns:
        raise ValueError(f"Missing '{amount_column}' column.")
    amounts = to_number(df[amount_column])
    total = float(amounts.sum())
    by_type = {}
    if income_type_column in df.columns:
        temp = df.copy()
        temp[amount_column] = amounts
        by_type = temp.groupby(income_type_column)[amount_column].sum().to_dict()
    return {"gross_income": round(total, 2), "income_by_type": by_type}
