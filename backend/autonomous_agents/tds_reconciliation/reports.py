import pandas as pd

from io import BytesIO


def generate_tds_report(result):

    output = BytesIO()

    summary = pd.DataFrame([

        {
            "Metric": key,
            "Value": value
        }

        for key, value in result["summary"].items()

    ])

    matched = pd.DataFrame(
        result["matched_records"]
    )

    exceptions = pd.DataFrame(
        result["exceptions"]
    )

    missing = pd.DataFrame(
        result["missing_in_company"]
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
            sheet_name="Matched Records",
            index=False
        )

        exceptions.to_excel(
            writer,
            sheet_name="Exceptions",
            index=False
        )

        missing.to_excel(
            writer,
            sheet_name="Missing Records",
            index=False
        )

    output.seek(0)

    return output