import pandas as pd


def extract_invoice_data(file_path):

    extension = file_path.lower().split(".")[-1]

    if extension == "csv":

        df = pd.read_csv(file_path)

    elif extension in ["xlsx", "xls"]:

        df = pd.read_excel(file_path)

    else:

        raise ValueError(
            "Only CSV and Excel files are supported."
        )

    if df.empty:

        raise ValueError(
            "The uploaded invoice file contains no records."
        )

    df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in df.columns
    ]

    return df