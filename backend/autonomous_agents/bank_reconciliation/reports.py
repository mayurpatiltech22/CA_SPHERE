import pandas as pd
from io import BytesIO


def generate_excel_report(result):

    output = BytesIO()

    summary = pd.DataFrame([

        {"Metric": key, "Value": value}

        for key, value in result["summary"].items()

    ])

    matched = pd.DataFrame(
        result["matched_transactions"]
    )

    unmatched_bank = pd.DataFrame(
        result["unmatched_bank_transactions"]
    )

    unmatched_ledger = pd.DataFrame(
        result["unmatched_ledger_transactions"]
    )

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary.to_excel(
            writer,
            sheet_name="Summary",
            index=False
        )

        matched.to_excel(
            writer,
            sheet_name="Matched",
            index=False
        )

        unmatched_bank.to_excel(
            writer,
            sheet_name="Unmatched Bank",
            index=False
        )

        unmatched_ledger.to_excel(
            writer,
            sheet_name="Unmatched Ledger",
            index=False
        )

    output.seek(0)

    return output