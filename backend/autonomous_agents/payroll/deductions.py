def calculate_deductions(df):

    df["employee_pf"] = 0.0

    pf_mask = df["pf_applicable"]

    df.loc[pf_mask, "employee_pf"] = (
        df.loc[pf_mask, "basic_salary"]
        * df.loc[pf_mask, "pf_rate_percent"]
        / 100
    )

    df["total_deductions"] = (
        df["employee_pf"]
        + df["professional_tax"]
        + df["tds"]
    )

    df["net_salary"] = (
        df["gross_salary"]
        - df["total_deductions"]
    )

    if (df["net_salary"] < 0).any():
        raise ValueError(
            "Total deductions exceed gross salary for one or more employees."
        )

    return df