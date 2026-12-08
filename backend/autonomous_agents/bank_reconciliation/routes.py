import os

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse

from .upload import save_uploaded_file, delete_temp_files
from .reconciliation import perform_reconciliation
from .reports import generate_excel_report


router = APIRouter(
    prefix="/bank-reconciliation",
    tags=["Bank Reconciliation"]
)

ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls"
}


def process_files(bank_statement, ledger):

    temp_paths = []

    try:

        bank_path = save_uploaded_file(
            bank_statement,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(bank_path)

        ledger_path = save_uploaded_file(
            ledger,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(ledger_path)

        result = perform_reconciliation(
            bank_path,
            ledger_path
        )

        return result

    finally:

        delete_temp_files(temp_paths)


@router.post("/process")
async def process_bank_reconciliation(

    bank_statement: UploadFile = File(...),

    ledger: UploadFile = File(...)

):

    try:

        return process_files(
            bank_statement,
            ledger
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_reconciliation_report(

    bank_statement: UploadFile = File(...),

    ledger: UploadFile = File(...)

):

    try:

        result = process_files(
            bank_statement,
            ledger
        )

        report = generate_excel_report(result)

        return StreamingResponse(

            report,

            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            headers={

                "Content-Disposition":
                "attachment; filename=bank_reconciliation_report.xlsx"

            }

        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )