import pandas as pd


def reconcile_tds(company_df, reference_df):

    company_df = company_df.copy()

    reference_df = reference_df.copy()

    company_df = company_df.reset_index(drop=True)

    reference_df = reference_df.reset_index(drop=True)

    match_columns = [
        "pan",
        "section",
        "financial_year",
        "quarter"
    ]

    matched = []

    exceptions = []

    used_reference_indices = set()

    # Process company records

    for company_index, company_row in company_df.iterrows():

        candidates = reference_df[
            (
                reference_df["pan"] == company_row["pan"]
            )
            &
            (
                reference_df["section"] == company_row["section"]
            )
            &
            (
                reference_df["financial_year"]
                == company_row["financial_year"]
            )
            &
            (
                reference_df["quarter"] == company_row["quarter"]
            )
        ]

        candidates = candidates[
            ~candidates.index.isin(used_reference_indices)
        ]

        if candidates.empty:

            exceptions.append({

                "pan": company_row["pan"],

                "section": company_row["section"],

                "quarter": company_row["quarter"],

                "issue": "Missing in reference records",

                "company_tds": float(company_row["tds_amount"]),

                "reference_tds": 0.0

            })

            continue

        # Select the closest candidate by transaction date.

        candidate_indices = list(candidates.index)

        reference_index = min(
            candidate_indices,
            key=lambda index: abs(
                (
                    reference_df.loc[index, "transaction_date"]
                    - company_row["transaction_date"]
                ).days
            )
        )

        reference_row = reference_df.loc[reference_index]

        used_reference_indices.add(reference_index)

        payment_difference = round(
            float(company_row["payment_amount"])
            - float(reference_row["payment_amount"]),
            2
        )

        tds_difference = round(
            float(company_row["tds_amount"])
            - float(reference_row["tds_amount"]),
            2
        )

        status = (
            "Matched"
            if payment_difference == 0 and tds_difference == 0
            else "Amount Mismatch"
        )

        matched.append({

            "pan": company_row["pan"],

            "section": company_row["section"],

            "financial_year": company_row["financial_year"],

            "quarter": company_row["quarter"],

            "company_payment": float(
                company_row["payment_amount"]
            ),

            "reference_payment": float(
                reference_row["payment_amount"]
            ),

            "payment_difference": payment_difference,

            "company_tds": float(
                company_row["tds_amount"]
            ),

            "reference_tds": float(
                reference_row["tds_amount"]
            ),

            "tds_difference": tds_difference,

            "status": status

        })

        if status != "Matched":

            exceptions.append({

                "pan": company_row["pan"],

                "section": company_row["section"],

                "quarter": company_row["quarter"],

                "issue": "Amount Mismatch",

                "company_tds": float(
                    company_row["tds_amount"]
                ),

                "reference_tds": float(
                    reference_row["tds_amount"]
                )

            })

    # Find records missing from the company register

    unmatched_reference = []

    for reference_index, row in reference_df.iterrows():

        if reference_index not in used_reference_indices:

            unmatched_reference.append({

                "pan": row["pan"],

                "section": row["section"],

                "financial_year": row["financial_year"],

                "quarter": row["quarter"],

                "tds_amount": float(row["tds_amount"]),

                "issue": "Missing in company records"

            })

    # Prepare summary

    matched_count = sum(
        1 for item in matched
        if item["status"] == "Matched"
    )

    mismatch_count = sum(
        1 for item in matched
        if item["status"] == "Amount Mismatch"
    )

    summary = {

        "company_records": len(company_df),

        "reference_records": len(reference_df),

        "matched_records": matched_count,

        "mismatched_records": mismatch_count,

        "missing_in_reference": sum(
            1 for item in exceptions
            if item["issue"] == "Missing in reference records"
        ),

        "missing_in_company": len(unmatched_reference),

        "total_exceptions": (
            len(exceptions) + len(unmatched_reference)
        )

    }

    return {

        "summary": summary,

        "matched_records": matched,

        "exceptions": exceptions,

        "missing_in_company": unmatched_reference

    }