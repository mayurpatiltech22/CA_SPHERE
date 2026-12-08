import pandas as pd

from io import BytesIO


def generate_gst_report(result):

    output = BytesIO()

    summary = pd.DataFrame([

        {
            "Metric": key,
            "Value": value
        }

        for key, value in result["summary"].items()

    ])

    sales = pd.DataFrame(
        result["sales_register"]
    )

    purchases = pd.DataFrame(
        result["purchase_register"]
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
            sheet_name="GST Summary",
            index=False
        )

        sales.to_excel(
            writer,
            sheet_name="Sales Register",
            index=False
        )

        purchases.to_excel(
            writer,
            sheet_name="Purchase Register",
            index=False
        )

        exceptions.to_excel(
            writer,
            sheet_name="Exceptions",
            index=False
        )

    output.seek(0)

    return output