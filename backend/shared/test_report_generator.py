from pathlib import Path

from shared.report_generator import (
    generate_pdf_report,
    generate_excel_report
)


print("\n========== CA_SPHERE REPORT GENERATOR TEST ==========\n")


try:

    # ======================================
    # TEST 1: PDF GENERATION
    # ======================================

    print("1. Testing PDF report generation...")

    pdf_result = generate_pdf_report(

        report_title="CA_SPHERE Financial Report",

        sections=[

            {
                "heading": "Company Information",

                "content": """
                Company Name: ABC Technologies
                Financial Year: 2026-27
                Report Type: Financial Summary
                """
            },

            {
                "heading": "Financial Summary",

                "content": [

                    ["Particulars", "Amount (INR)"],

                    ["Total Revenue", "500000"],

                    ["Total Expenses", "300000"],

                    ["Net Profit", "200000"]

                ]
            },

            {
                "heading": "Observations",

                "content": """
                The company reported a net profit
                of INR 200000 based on the supplied
                sample figures.
                """
            }

        ]

    )

    print("PASS: PDF report generated")

    print("PDF:", pdf_result["file_path"])


    # ======================================
    # TEST 2: EXCEL GENERATION
    # ======================================

    print("\n2. Testing Excel report generation...")

    excel_result = generate_excel_report(

        report_title="CA_SPHERE Financial Data",

        sheets={

            "Financial Summary": [

                {
                    "Particulars": "Total Revenue",
                    "Amount": 500000
                },

                {
                    "Particulars": "Total Expenses",
                    "Amount": 300000
                },

                {
                    "Particulars": "Net Profit",
                    "Amount": 200000
                }

            ],

            "Transactions": [

                {
                    "Transaction ID": "TXN001",
                    "Description": "Sales",
                    "Amount": 500000
                },

                {
                    "Transaction ID": "TXN002",
                    "Description": "Expenses",
                    "Amount": 300000
                }

            ]

        }

    )

    print("PASS: Excel report generated")

    print("Excel:", excel_result["file_path"])


    # ======================================
    # TEST 3: FILE EXISTENCE
    # ======================================

    print("\n3. Checking generated files...")

    pdf_exists = Path(
        pdf_result["file_path"]
    ).exists()

    excel_exists = Path(
        excel_result["file_path"]
    ).exists()

    assert pdf_exists, "PDF file not found"

    assert excel_exists, "Excel file not found"

    print("PASS: Both files exist")


    print("\n==============================================")

    print("ALL REPORT GENERATOR TESTS PASSED")

    print("==============================================")


except Exception as e:

    print("\nREPORT GENERATOR TEST FAILED!")

    print("Error:", str(e))