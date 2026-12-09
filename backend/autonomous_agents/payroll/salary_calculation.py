def calculate_gross_salary(df):

    df["gross_salary"] = (
        df["basic_salary"]
        + df["hra"]
        + df["allowances"]
    )

    return df