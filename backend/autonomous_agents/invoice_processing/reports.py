import pandas as pd
from io import BytesIO


def generate_invoice_report(result):

    output = BytesIO()

    summary = pd.DataFrame([

        {
            "Metric": key,
            "Value": value
        }

        for key, value in result["summary"].items()

    ])

    processed = pd.DataFrame(
        result["processed_invoices"]
    )

    exceptions = pd.DataFrame(
        result["exceptions"]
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

        processed.to_excel(
            writer,
            sheet_name="Processed Invoices",
            index=False
        )

        exceptions.to_excel(
            writer,
            sheet_name="Exceptions",
            index=False
        )

    output.seek(0)

    return output