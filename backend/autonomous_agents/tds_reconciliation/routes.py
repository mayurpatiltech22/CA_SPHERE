from fastapi import APIRouter, UploadFile, File, HTTPException

from fastapi.responses import StreamingResponse

from ..invoice_processing.upload import (
    save_uploaded_file,
    delete_temp_files
)

from .extraction import extract_tds_data

from .validation import validate_tds_data

from .reconciliation import reconcile_tds

from .reports import generate_tds_report


router = APIRouter(
    prefix="/tds-reconciliation",
    tags=["TDS Reconciliation Agent"]
)


ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls"
}


def process_tds_files(company_file, reference_file):

    temp_paths = []

    try:

        company_path = save_uploaded_file(
            company_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(company_path)

        reference_path = save_uploaded_file(
            reference_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(reference_path)

        # Extract records

        company_df = extract_tds_data(company_path)

        reference_df = extract_tds_data(reference_path)

        # Validate records

        company_df = validate_tds_data(
            company_df,
            "Company TDS Register"
        )

        reference_df = validate_tds_data(
            reference_df,
            "Reference TDS Register"
        )

        # Reconcile

        result = reconcile_tds(
            company_df,
            reference_df
        )

        return result

    finally:

        delete_temp_files(temp_paths)


@router.post("/reconcile")
async def reconcile_tds_api(

    company_file: UploadFile = File(...),

    reference_file: UploadFile = File(...)

):

    try:

        return process_tds_files(
            company_file,
            reference_file
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_tds_report(

    company_file: UploadFile = File(...),

    reference_file: UploadFile = File(...)

):

    try:

        result = process_tds_files(
            company_file,
            reference_file
        )

        report = generate_tds_report(result)

        return StreamingResponse(

            report,

            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            headers={

                "Content-Disposition":
                "attachment; filename=tds_reconciliation_report.xlsx"

            }

        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )