import pandas as pd

from .gst_calculation import calculate_gst


def prepare_gst_return(sales_df, purchase_df):

    sales_df = sales_df.copy()

    purchase_df = purchase_df.copy()

    sales_results = []

    purchase_results = []

    exceptions = []

    # Process sales register

    sales_duplicates = sales_df.duplicated(
        subset=["invoice_number"],
        keep=False
    )

    for index, row in sales_df.iterrows():

        gst_result = calculate_gst(
            row["taxable_value"],
            row["gst_rate"],
            row["customer_gstin"],
            row["place_of_supply"]
        )

        issues = []

        if sales_duplicates.iloc[index]:

            issues.append("Duplicate Sales Invoice")

        record = {

            "invoice_number": str(row["invoice_number"]),

            "invoice_date": str(row["invoice_date"].date()),

            "customer_gstin": str(row["customer_gstin"]),

            "place_of_supply": str(row["place_of_supply"]),

            **gst_result,

            "status": "Needs Review" if issues else "Processed",

            "issues": "; ".join(issues)

        }

        sales_results.append(record)

        for issue in issues:

            exceptions.append({

                "register": "Sales",

                "invoice_number": str(row["invoice_number"]),

                "issue": issue

            })

    # Process purchase register

    purchase_duplicates = purchase_df.duplicated(
        subset=["invoice_number", "supplier_gstin"],
        keep=False
    )

    for index, row in purchase_df.iterrows():

        gst_result = calculate_gst(
            row["taxable_value"],
            row["gst_rate"],
            row["supplier_gstin"],
            row["place_of_supply"]
        )

        issues = []

        if purchase_duplicates.iloc[index]:

            issues.append("Duplicate Purchase Invoice")

        eligible = bool(row["itc_eligible"])

        record = {

            "invoice_number": str(row["invoice_number"]),

            "invoice_date": str(row["invoice_date"].date()),

            "supplier_gstin": str(row["supplier_gstin"]),

            "place_of_supply": str(row["place_of_supply"]),

            **gst_result,

            "itc_eligible": eligible,

            "eligible_itc": (
                gst_result["total_gst"] if eligible else 0.0
            ),

            "status": "Needs Review" if issues else "Processed",

            "issues": "; ".join(issues)

        }

        purchase_results.append(record)

        for issue in issues:

            exceptions.append({

                "register": "Purchase",

                "invoice_number": str(row["invoice_number"]),

                "issue": issue

            })

    # Calculate outward supply summary

    total_sales_taxable = sum(
        item["taxable_value"] for item in sales_results
    )

    total_sales_cgst = sum(
        item["cgst"] for item in sales_results
    )

    total_sales_sgst = sum(
        item["sgst"] for item in sales_results
    )

    total_sales_igst = sum(
        item["igst"] for item in sales_results
    )

    # Calculate purchase and ITC summary

    total_purchase_taxable = sum(
        item["taxable_value"] for item in purchase_results
    )

    total_purchase_gst = sum(
        item["total_gst"] for item in purchase_results
    )

    eligible_itc = sum(
        item["eligible_itc"] for item in purchase_results
    )

    # Net tax before other adjustments

    output_tax = (
        total_sales_cgst +
        total_sales_sgst +
        total_sales_igst
    )

    net_tax_before_adjustments = round(
        output_tax - eligible_itc,
        2
    )

    summary = {

        "total_sales_invoices": len(sales_results),

        "total_purchase_invoices": len(purchase_results),

        "sales_taxable_value": round(
            total_sales_taxable, 2
        ),

        "sales_cgst": round(total_sales_cgst, 2),

        "sales_sgst": round(total_sales_sgst, 2),

        "sales_igst": round(total_sales_igst, 2),

        "purchase_taxable_value": round(
            total_purchase_taxable, 2
        ),

        "purchase_gst": round(total_purchase_gst, 2),

        "eligible_itc": round(eligible_itc, 2),

        "output_tax": round(output_tax, 2),

        "net_tax_before_adjustments": net_tax_before_adjustments,

        "total_exceptions": len(exceptions)

    }

    return {

        "summary": summary,

        "sales_register": sales_results,

        "purchase_register": purchase_results,

        "exceptions": exceptions

    }