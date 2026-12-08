import os

from fastapi import APIRouter, UploadFile, File, HTTPException

from fastapi.responses import StreamingResponse

from .validation import validate_gst_register

from .return_preparation import prepare_gst_return

from .reports import generate_gst_report

from ..invoice_processing.upload import (
    save_uploaded_file,
    delete_temp_files
)

from ..invoice_processing.extraction import (
    extract_invoice_data
)


router = APIRouter(
    prefix="/gst-return",
    tags=["GST Return Preparation Agent"]
)


ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls"
}


def process_gst_files(sales_file, purchase_file):

    temp_paths = []

    try:

        sales_path = save_uploaded_file(
            sales_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(sales_path)

        purchase_path = save_uploaded_file(
            purchase_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(purchase_path)

        # Extract data

        sales_df = extract_invoice_data(sales_path)

        purchase_df = extract_invoice_data(purchase_path)

        # Validate data

        sales_df = validate_gst_register(
            sales_df,
            "sales"
        )

        purchase_df = validate_gst_register(
            purchase_df,
            "purchase"
        )

        # Prepare GST return

        result = prepare_gst_return(
            sales_df,
            purchase_df
        )

        return result

    finally:

        delete_temp_files(temp_paths)


@router.post("/prepare")
async def prepare_gst_return_api(

    sales_file: UploadFile = File(...),

    purchase_file: UploadFile = File(...)

):

    try:

        return process_gst_files(
            sales_file,
            purchase_file
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_gst_report(

    sales_file: UploadFile = File(...),

    purchase_file: UploadFile = File(...)

):

    try:

        result = process_gst_files(
            sales_file,
            purchase_file
        )

        report = generate_gst_report(result)

        return StreamingResponse(

            report,

            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            headers={

                "Content-Disposition":
                "attachment; filename=gst_preparation_report.xlsx"

            }

        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )