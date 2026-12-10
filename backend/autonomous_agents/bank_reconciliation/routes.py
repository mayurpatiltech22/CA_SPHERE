from datetime import datetime, timezone
import os
import tempfile
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)
from fastapi.responses import StreamingResponse

from .upload import save_uploaded_file, delete_temp_files
from .reconciliation import perform_reconciliation
from .reports import generate_excel_report

from shared.authentication import get_current_user_context
from shared.storage import upload_file


router = APIRouter(
    prefix="/bank-reconciliation",
    tags=["Bank Reconciliation"]
)

ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls"
}


def insert_audit_log(supabase, user_id, action, entity_type, entity_id, details=None):
    """Save an activity in the audit log."""

    supabase.table("audit_logs").insert({
        "user_id": user_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "details": details or {}
    }).execute()


def create_processing_job(supabase, user_id):
    """Create a new bank reconciliation processing job."""

    response = supabase.table("processing_jobs").insert({
        "job_name": "Bank Reconciliation",
        "module_type": "bank_reconciliation",
        "status": "processing",
        "created_by": user_id
    }).execute()

    if not response.data:
        raise Exception("Could not create processing job.")

    return response.data[0]["id"]


def save_uploaded_document(
    supabase,
    user_id,
    job_id,
    file_name,
    file_path,
    storage_path
):
    """Save uploaded document metadata."""

    response = supabase.table("uploaded_documents").insert({
        "job_id": job_id,
        "file_name": file_name,
        "file_type": os.path.splitext(file_name)[1].lower(),
        "storage_path": storage_path,
        "file_size": os.path.getsize(file_path),
        "uploaded_by": user_id
    }).execute()

    if not response.data:
        raise Exception(f"Could not save metadata for {file_name}.")

    return response.data[0]["id"]


def save_processing_result(supabase, job_id, result):
    """Save reconciliation output in processing_results."""

    supabase.table("processing_results").insert({
        "job_id": job_id,
        "module_type": "bank_reconciliation",
        "feature_name": "transaction_matching",
        "result_data": result,
        "status": "completed"
    }).execute()


def save_processing_exception(supabase, job_id, error):
    """Record a processing failure."""

    try:
        supabase.table("exceptions").insert({
            "job_id": job_id,
            "exception_type": "Bank Reconciliation Error",
            "description": str(error),
            "severity": "high",
            "is_resolved": False
        }).execute()
    except Exception:
        pass


def process_files(
    bank_statement,
    ledger,
    context
):
    temp_paths = []
    job_id = None

    supabase = context["supabase"]
    user_id = context["user"]["id"]
    access_token = context["access_token"]

    try:
        # 1. Create processing job
        job_id = create_processing_job(supabase, user_id)

        # 2. Save uploaded files temporarily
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

        # 3. Upload original files to Supabase Storage
        unique_folder = f"bank-reconciliation/{job_id}"

        bank_storage = upload_file(
            bank_path,
            user_id,
            access_token,
            destination_path=f"{unique_folder}/bank_statement{os.path.splitext(bank_statement.filename or '')[1].lower()}"
        )

        ledger_storage = upload_file(
            ledger_path,
            user_id,
            access_token,
            destination_path=f"{unique_folder}/ledger{os.path.splitext(ledger.filename or '')[1].lower()}"
        )

        # 4. Save uploaded document metadata
        save_uploaded_document(
            supabase,
            user_id,
            job_id,
            bank_statement.filename or "bank_statement",
            bank_path,
            bank_storage["storage_path"]
        )

        save_uploaded_document(
            supabase,
            user_id,
            job_id,
            ledger.filename or "ledger",
            ledger_path,
            ledger_storage["storage_path"]
        )

        # 5. Perform existing reconciliation
        result = perform_reconciliation(
            bank_path,
            ledger_path
        )

        # 6. Save results in database
        save_processing_result(
            supabase,
            job_id,
            result
        )

        # 7. Mark job as completed
        supabase.table("processing_jobs").update({
            "status": "completed",
            "completed_at": datetime.now(timezone.utc).isoformat()
        }).eq("id", job_id).execute()

        # 8. Audit log
        insert_audit_log(
            supabase,
            user_id,
            "bank_reconciliation_completed",
            "processing_jobs",
            job_id,
            {
                "summary": result["summary"]
            }
        )

        result["job_id"] = job_id

        return result

    except Exception as error:

        if job_id:

            try:
                supabase.table("processing_jobs").update({
                    "status": "failed",
                    "completed_at": "now()"
                }).eq("id", job_id).execute()

                save_processing_exception(
                    supabase,
                    job_id,
                    error
                )

                insert_audit_log(
                    supabase,
                    user_id,
                    "bank_reconciliation_failed",
                    "processing_jobs",
                    job_id,
                    {"error": str(error)}
                )

            except Exception:
                pass

        raise

    finally:
        delete_temp_files(temp_paths)


@router.post("/process")
async def process_bank_reconciliation(
    bank_statement: UploadFile = File(...),
    ledger: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    try:
        return process_files(
            bank_statement,
            ledger,
            context
        )

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_reconciliation_report(
    bank_statement: UploadFile = File(...),
    ledger: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    report_path = None

    try:
        # 1. Perform reconciliation
        result = process_files(
            bank_statement,
            ledger,
            context
        )

        job_id = result["job_id"]

        supabase = context["supabase"]
        user_id = context["user"]["id"]
        access_token = context["access_token"]

        # 2. Generate Excel report
        report = generate_excel_report(result)

        # 3. Save report temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".xlsx"
        ) as temp_file:

            report_path = temp_file.name
            temp_file.write(report.getvalue())

        # 4. Upload report to Supabase Storage
        report_upload = upload_file(
            report_path,
            user_id,
            access_token,
            destination_path=(
                f"bank-reconciliation/{job_id}/"
                f"bank_reconciliation_report.xlsx"
            )
        )

        # 5. Save generated report metadata
        supabase.table("generated_reports").insert({
            "job_id": job_id,
            "report_name": "Bank Reconciliation Report",
            "report_type": "xlsx",
            "storage_path": report_upload["storage_path"],
            "generated_by": user_id
        }).execute()

        # 6. Audit log
        insert_audit_log(
            supabase,
            user_id,
            "bank_reconciliation_report_generated",
            "processing_jobs",
            job_id,
            {
                "storage_path": report_upload["storage_path"]
            }
        )

        # 7. Return downloadable Excel file
        report.seek(0)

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

    finally:

        if report_path and os.path.exists(report_path):
            os.remove(report_path)
