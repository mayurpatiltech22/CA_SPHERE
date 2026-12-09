import pandas as pd

from pathlib import Path
from reportlab.pdfgen import canvas

from shared.extraction import extract_document


def create_sample_files():

    # 1. Create sample CSV
    csv_data = {
        "Invoice_ID": ["INV001", "INV002", "INV003"],
        "Client": ["ABC Ltd", "XYZ Ltd", "PQR Ltd"],
        "Amount": [15000, 22000, 18000]
    }

    dataframe = pd.DataFrame(csv_data)

    dataframe.to_csv(
        "sample_data.csv",
        index=False
    )

    # 2. Create sample Excel
    with pd.ExcelWriter("sample_data.xlsx") as writer:

        dataframe.to_excel(
            writer,
            sheet_name="Invoices",
            index=False
        )

        dataframe.to_excel(
            writer,
            sheet_name="Payments",
            index=False
        )

    # 3. Create sample PDF
    pdf = canvas.Canvas("sample_document.pdf")

    pdf.drawString(
        100,
        750,
        "CA_SPHERE Document Extraction Test"
    )

    pdf.drawString(
        100,
        720,
        "Invoice Number: INV001"
    )

    pdf.drawString(
        100,
        690,
        "Client: ABC Limited"
    )

    pdf.drawString(
        100,
        660,
        "Amount: 15000"
    )

    pdf.save()


def test_extraction():

    try:

        print("\nCreating sample documents...")

        create_sample_files()

        # ==================================
        # CSV TEST
        # ==================================

        print("\n1. Testing CSV extraction...")

        csv_result = extract_document(
            "sample_data.csv"
        )

        print("File:", csv_result["file_name"])
        print("Rows:", csv_result["total_rows"])
        print("Columns:", csv_result["columns"])

        # ==================================
        # EXCEL TEST
        # ==================================

        print("\n2. Testing Excel extraction...")

        excel_result = extract_document(
            "sample_data.xlsx"
        )

        print("File:", excel_result["file_name"])
        print("Sheets:", excel_result["total_sheets"])

        for sheet_name, sheet_data in excel_result["sheets"].items():

            print(
                sheet_name,
                "Rows:",
                sheet_data["total_rows"]
            )

        # ==================================
        # PDF TEST
        # ==================================

        print("\n3. Testing PDF extraction...")

        pdf_result = extract_document(
            "sample_document.pdf"
        )

        print("File:", pdf_result["file_name"])
        print("Pages:", pdf_result["total_pages"])
        print("Extracted Text:")
        print(pdf_result["full_text"])

        print("\nSUCCESS: All extraction tests passed!")

    except Exception as error:

        print("\nEXTRACTION TEST FAILED!")
        print("Error:", error)

    finally:

        # Remove sample files
        for filename in [
            "sample_data.csv",
            "sample_data.xlsx",
            "sample_document.pdf"
        ]:

            path = Path(filename)

            if path.exists():
                path.unlink()


if __name__ == "__main__":
    test_extraction()