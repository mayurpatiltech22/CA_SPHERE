import pymupdf
import pandas as pd

from pathlib import Path


# Supported document formats
SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".csv",
    ".xlsx",
    ".xls"
}


def validate_document(file_path):
    """
    Validate document existence and format.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported document format: {path.suffix}"
        )

    return path


# ==========================================
# 1. PDF EXTRACTION
# ==========================================

def extract_pdf(file_path):
    """
    Extract text page by page from PDF.
    """

    path = validate_document(file_path)

    pages = []
    complete_text = []

    with pymupdf.open(path) as pdf:

        metadata = pdf.metadata

        for page_number, page in enumerate(pdf, start=1):

            text = page.get_text("text")

            pages.append({
                "page_number": page_number,
                "text": text
            })

            complete_text.append(text)

    return {
        "file_name": path.name,
        "file_type": "pdf",
        "total_pages": len(pages),
        "metadata": metadata,
        "pages": pages,
        "full_text": "\n".join(complete_text)
    }


# ==========================================
# 2. CSV EXTRACTION
# ==========================================

def extract_csv(file_path):
    """
    Extract structured data from CSV.
    """

    path = validate_document(file_path)

    dataframe = pd.read_csv(path)

    # Convert NaN values to None for JSON compatibility
    dataframe = dataframe.astype(object).where(
        pd.notna(dataframe),
        None
    )

    return {
        "file_name": path.name,
        "file_type": "csv",
        "columns": dataframe.columns.tolist(),
        "total_rows": len(dataframe),
        "records": dataframe.to_dict(orient="records")
    }


# ==========================================
# 3. EXCEL EXTRACTION
# ==========================================

def extract_excel(file_path):
    """
    Extract data from all sheets of an Excel file.
    """

    path = validate_document(file_path)

    sheets = {}

    # Automatically close Excel file after extraction
    with pd.ExcelFile(path) as excel_file:

        for sheet_name in excel_file.sheet_names:

            dataframe = pd.read_excel(
                excel_file,
                sheet_name=sheet_name
            )

            dataframe = dataframe.astype(object).where(
                pd.notna(dataframe),
                None
            )

            sheets[sheet_name] = {
                "columns": dataframe.columns.tolist(),
                "total_rows": len(dataframe),
                "records": dataframe.to_dict(orient="records")
            }

    return {
        "file_name": path.name,
        "file_type": path.suffix.lower().replace(".", ""),
        "total_sheets": len(sheets),
        "sheets": sheets
    }

# ==========================================
# 4. COMMON DOCUMENT EXTRACTION
# ==========================================

def extract_document(file_path):
    """
    Automatically identify file format
    and call the appropriate extraction function.
    """

    path = validate_document(file_path)

    extension = path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf(path)

    elif extension == ".csv":
        return extract_csv(path)

    elif extension in [".xlsx", ".xls"]:
        return extract_excel(path)

    else:
        raise ValueError("Unsupported document format")