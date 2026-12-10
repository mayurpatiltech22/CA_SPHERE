import os
import json
import tempfile

from datetime import datetime, timezone

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)

from fastapi.responses import StreamingResponse

from .upload import (
    save_uploaded_file,
    delete_temp_files
)

from .extraction import extract_invoice_data
from .validation import validate_invoice_data
from .invoice_processing import process_invoices
from .reports import generate_invoice_report

from shared.authentication import get_current_user_context
from shared.storage import upload_file


router = APIRouter(
    prefix="/invoice-processing",
    tags=["Invoice Processing Agent"]
)


ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls"
}


def insert_audit_log(
    supabase,
    user_id,
    action,
    entity_type,
    entity_id,
    details=None
):
    """Save activity in audit logs."""

    supabase.table("audit_logs").insert({
        "user_id": user_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "details": details or {}
    }).execute()


def create_processing_job(supabase, user_id):
    """Create invoice processing job."""

    response = supabase.table("processing_jobs").insert({

        "job_name": "Invoice Processing",

        "module_type": "invoice_processing",

        "status": "processing",

        "created_by": user_id

    }).execute()

    if not response.data:
        raise Exception("Could not create invoice processing job.")

    return response.data[0]["id"]


def save_uploaded_document(
    supabase,
    user_id,
    job_id,
    file_name,
    file_path,
    storage_path
):
    """Save invoice document metadata."""

    response = supabase.table("uploaded_documents").insert({

        "job_id": job_id,

        "file_name": file_name,

        "file_type": os.path.splitext(file_name)[1].lower(),

        "storage_path": storage_path,

        "file_size": os.path.getsize(file_path),

        "uploaded_by": user_id

    }).execute()

    if not response.data:
        raise Exception("Could not save uploaded document metadata.")

    return response.data[0]["id"]


def save_extracted_invoice_data(
    supabase,
    job_id,
    document_id,
    df
):
    """Save extracted invoice records."""

    extracted_records = json.loads(
        df.to_json(
            orient="records",
            date_format="iso"
        )
    )

    supabase.table("extracted_data").insert({

        "document_id": document_id,

        "job_id": job_id,

        "extraction_type": "invoice_register",

        "extracted_content": {

            "row_count": len(extracted_records),

            "records": extracted_records

        }

    }).execute()


def save_processing_result(
    supabase,
    job_id,
    result
):
    """Save processed invoice results."""

    supabase.table("processing_results").insert({

        "job_id": job_id,

        "module_type": "invoice_processing",

        "feature_name": "invoice_validation_and_processing",

        "result_data": result,

        "status": "completed"

    }).execute()


def save_invoice_exceptions(
    supabase,
    job_id,
    exceptions
):
    """Save individual invoice exceptions."""

    for exception in exceptions:

        supabase.table("exceptions").insert({

            "job_id": job_id,

            "exception_type": exception["issue"],

            "description": (
                f"Invoice: {exception['invoice_number']} | "
                f"Vendor: {exception['vendor']} | "
                f"Amount: {exception['amount']}"
            ),

            "severity": "medium",

            "is_resolved": False

        }).execute()


def process_invoice_file(
    uploaded_file,
    context
):

    temp_paths = []

    job_id = None

    supabase = context["supabase"]

    user_id = context["user"]["id"]

    access_token = context["access_token"]

    try:

        # 1. Create processing job

        job_id = create_processing_job(
            supabase,
            user_id
        )

        # 2. Save uploaded file temporarily

        file_path = save_uploaded_file(
            uploaded_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(file_path)

        # 3. Upload original file to Supabase Storage

        extension = os.path.splitext(
            uploaded_file.filename or ""
        )[1].lower()

        storage_result = upload_file(

            file_path,

            user_id,

            access_token,

            destination_path=(
                f"invoice-processing/{job_id}/"
                f"invoice_register{extension}"
            )

        )

        # 4. Save document metadata

        document_id = save_uploaded_document(

            supabase,

            user_id,

            job_id,

            uploaded_file.filename or "invoice_register",

            file_path,

            storage_result["storage_path"]

        )

        # 5. Extract invoice data

        df = extract_invoice_data(file_path)

        # 6. Validate invoice data

        df = validate_invoice_data(df)

        # 7. Save extracted invoice data

        save_extracted_invoice_data(

            supabase,

            job_id,

            document_id,

            df

        )

        # 8. Process invoices

        result = process_invoices(df)

        # 9. Save invoice exceptions

        save_invoice_exceptions(

            supabase,

            job_id,

            result["exceptions"]

        )

        # 10. Save processing results

        save_processing_result(

            supabase,

            job_id,

            result

        )

        # 11. Mark job completed

        supabase.table("processing_jobs").update({

            "status": "completed",

            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()

        }).eq("id", job_id).execute()

        # 12. Audit log

        insert_audit_log(

            supabase,

            user_id,

            "invoice_processing_completed",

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

                    "completed_at": datetime.now(
                        timezone.utc
                    ).isoformat()

                }).eq("id", job_id).execute()

                supabase.table("exceptions").insert({

                    "job_id": job_id,

                    "exception_type": "Invoice Processing Failure",

                    "description": str(error),

                    "severity": "high",

                    "is_resolved": False

                }).execute()

                insert_audit_log(

                    supabase,

                    user_id,

                    "invoice_processing_failed",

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
async def process_invoice_register(

    file: UploadFile = File(...),

    context: dict = Depends(get_current_user_context)

):

    try:

        return process_invoice_file(

            file,

            context

        )

    except Exception as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )


@router.post("/download-report")
async def download_invoice_report(

    file: UploadFile = File(...),

    context: dict = Depends(get_current_user_context)

):

    report_path = None

    try:

        # 1. Process invoice register

        result = process_invoice_file(

            file,

            context

        )

        job_id = result["job_id"]

        supabase = context["supabase"]

        user_id = context["user"]["id"]

        access_token = context["access_token"]

        # 2. Generate Excel report

        report = generate_invoice_report(result)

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

                f"invoice-processing/{job_id}/"

                "invoice_processing_report.xlsx"

            )

        )

        # 5. Save generated report metadata

        supabase.table("generated_reports").insert({

            "job_id": job_id,

            "report_name": "Invoice Processing Report",

            "report_type": "xlsx",

            "storage_path": report_upload["storage_path"],

            "generated_by": user_id

        }).execute()

        # 6. Audit log

        insert_audit_log(

            supabase,

            user_id,

            "invoice_processing_report_generated",

            "processing_jobs",

            job_id,

            {

                "storage_path": report_upload["storage_path"]

            }

        )

        # 7. Return Excel report

        report.seek(0)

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

    finally:

        if report_path and os.path.exists(report_path):

            os.remove(report_path)