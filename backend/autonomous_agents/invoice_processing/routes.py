from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse

from .upload import (
    save_uploaded_file,
    delete_temp_files
)

from .extraction import extract_invoice_data

from .validation import validate_invoice_data

from .invoice_processing import process_invoices

from .reports import generate_invoice_report


router = APIRouter(
    prefix="/invoice-processing",
    tags=["Invoice Processing Agent"]
)


ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls"
}


def process_invoice_file(uploaded_file):

    temp_paths = []

    try:

        file_path = save_uploaded_file(
            uploaded_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(file_path)

        # Extract invoice data

        df = extract_invoice_data(file_path)

        # Validate invoice data

        df = validate_invoice_data(df)

        # Process invoices

        result = process_invoices(df)

        return result

    finally:

        delete_temp_files(temp_paths)


@router.post("/process")
async def process_invoice_register(
    file: UploadFile = File(...)
):

    try:

        return process_invoice_file(file)

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_invoice_report(
    file: UploadFile = File(...)
):

    try:

        result = process_invoice_file(file)

        report = generate_invoice_report(result)

        return StreamingResponse(

            report,

            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            headers={

                "Content-Disposition":
                "attachment; filename=invoice_processing_report.xlsx"

            }

        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )