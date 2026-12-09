import pandas as pd


def process_invoices(df):

    df = df.copy()

    processed_invoices = []

    exceptions = []

    # Identify duplicate invoices

    duplicate_mask = df.duplicated(
        subset=["invoice_number", "vendor"],
        keep=False
    )

    for index, row in df.iterrows():

        issues = []

        invoice_number = str(row["invoice_number"])

        vendor = str(row["vendor"])

        taxable_value = float(row["taxable_value"])

        gst_rate = float(row["gst_rate"])

        gst_amount = float(row["gst_amount"])

        total_amount = float(row["total_amount"])

        # 1. Duplicate invoice detection

        if duplicate_mask.iloc[index]:

            issues.append(
                "Possible Duplicate Invoice"
            )

        # 2. GST calculation verification

        expected_gst = round(
            taxable_value * gst_rate / 100,
            2
        )

        if abs(gst_amount - expected_gst) > 0.02:

            issues.append(
                "GST Amount Mismatch"
            )

        # 3. Total amount verification

        expected_total = round(
            taxable_value + gst_amount,
            2
        )

        if abs(total_amount - expected_total) > 0.02:

            issues.append(
                "Invoice Total Mismatch"
            )

        # 4. Classify invoice

        if issues:

            status = "Needs Review"

        else:

            status = "Valid"

        invoice_result = {

            "invoice_number": invoice_number,

            "invoice_date": str(
                row["invoice_date"].date()
            ),

            "vendor": vendor,

            "taxable_value": round(
                taxable_value, 2
            ),

            "gst_rate": gst_rate,

            "gst_amount": round(
                gst_amount, 2
            ),

            "total_amount": round(
                total_amount, 2
            ),

            "status": status,

            "issues": "; ".join(issues)

        }

        processed_invoices.append(invoice_result)

        # Add exceptions separately

        for issue in issues:

            exceptions.append({

                "invoice_number": invoice_number,

                "vendor": vendor,

                "issue": issue,

                "amount": round(total_amount, 2)

            })

    valid_count = sum(
        1 for invoice in processed_invoices
        if invoice["status"] == "Valid"
    )

    review_count = sum(
        1 for invoice in processed_invoices
        if invoice["status"] == "Needs Review"
    )

    summary = {

        "total_invoices": len(processed_invoices),

        "valid_invoices": valid_count,

        "invoices_needing_review": review_count,

        "total_taxable_value": round(
            sum(
                invoice["taxable_value"]
                for invoice in processed_invoices
            ),
            2
        ),

        "total_gst": round(
            sum(
                invoice["gst_amount"]
                for invoice in processed_invoices
            ),
            2
        ),

        "total_invoice_value": round(
            sum(
                invoice["total_amount"]
                for invoice in processed_invoices
            ),
            2
        ),

        "total_exceptions": len(exceptions)

    }

    return {

        "summary": summary,

        "processed_invoices": processed_invoices,

        "exceptions": exceptions

    }