import pandas as pd


def extract_transactions(file_path):

    extension = file_path.lower().split(".")[-1]

    if extension == "csv":

        df = pd.read_csv(file_path)

    elif extension in ["xlsx", "xls"]:

        df = pd.read_excel(file_path)

    else:

        raise ValueError("Unsupported file format.")

    if df.empty:
        raise ValueError("The uploaded file contains no transactions.")

    df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in df.columns
    ]

    return df