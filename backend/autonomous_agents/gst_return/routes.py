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

from shared.authentication import get_current_user_context
from shared.storage import upload_file


router = APIRouter(
    prefix="/gst-return",
    tags=["GST Return Preparation Agent"]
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
    supabase.table("audit_logs").insert({
        "user_id": user_id,
        "action": action,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "details": details or {}
    }).execute()


def create_processing_job(supabase, user_id):

    response = supabase.table("processing_jobs").insert({
        "job_name": "GST Return Preparation",
        "module_type": "gst_return",
        "status": "processing",
        "created_by": user_id
    }).execute()

    if not response.data:
        raise Exception("Could not create GST processing job.")

    return response.data[0]["id"]


def save_uploaded_document(
    supabase,
    user_id,
    job_id,
    file_name,
    file_path,
    storage_path,
    register_type
):

    response = supabase.table("uploaded_documents").insert({
        "job_id": job_id,
        "file_name": file_name,
        "file_type": os.path.splitext(file_name)[1].lower(),
        "storage_path": storage_path,
        "file_size": os.path.getsize(file_path),
        "uploaded_by": user_id
    }).execute()

    if not response.data:
        raise Exception(
            f"Could not save {register_type} document metadata."
        )

    return response.data[0]["id"]


def save_extracted_gst_data(
    supabase,
    job_id,
    document_id,
    df,
    register_type
):

    records = json.loads(
        df.to_json(
            orient="records",
            date_format="iso"
        )
    )

    supabase.table("extracted_data").insert({
        "document_id": document_id,
        "job_id": job_id,
        "extraction_type": f"{register_type}_register",
        "extracted_content": {
            "register_type": register_type,
            "row_count": len(records),
            "records": records
        }
    }).execute()


def save_gst_exceptions(
    supabase,
    job_id,
    exceptions
):

    for exception in exceptions:

        supabase.table("exceptions").insert({
            "job_id": job_id,
            "exception_type": exception["issue"],
            "description": (
                f"Register: {exception['register']} | "
                f"Invoice: {exception['invoice_number']}"
            ),
            "severity": "medium",
            "is_resolved": False
        }).execute()


def save_gst_processing_result(
    supabase,
    job_id,
    result
):

    supabase.table("processing_results").insert({
        "job_id": job_id,
        "module_type": "gst_return",
        "feature_name": "gst_return_preparation",
        "result_data": result,
        "status": "completed"
    }).execute()


def process_gst_files(
    sales_file,
    purchase_file,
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

        # 2. Save sales register temporarily

        sales_path = save_uploaded_file(
            sales_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(sales_path)

        # 3. Save purchase register temporarily

        purchase_path = save_uploaded_file(
            purchase_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(purchase_path)

        # 4. Upload sales register to Supabase Storage

        sales_extension = os.path.splitext(
            sales_file.filename or ""
        )[1].lower()

        sales_storage = upload_file(
            sales_path,
            user_id,
            access_token,
            destination_path=(
                f"gst-return/{job_id}/sales_register"
                f"{sales_extension}"
            )
        )

        # 5. Upload purchase register to Supabase Storage

        purchase_extension = os.path.splitext(
            purchase_file.filename or ""
        )[1].lower()

        purchase_storage = upload_file(
            purchase_path,
            user_id,
            access_token,
            destination_path=(
                f"gst-return/{job_id}/purchase_register"
                f"{purchase_extension}"
            )
        )

        # 6. Save document metadata

        sales_document_id = save_uploaded_document(
            supabase,
            user_id,
            job_id,
            sales_file.filename or "sales_register",
            sales_path,
            sales_storage["storage_path"],
            "sales"
        )

        purchase_document_id = save_uploaded_document(
            supabase,
            user_id,
            job_id,
            purchase_file.filename or "purchase_register",
            purchase_path,
            purchase_storage["storage_path"],
            "purchase"
        )

        # 7. Extract register data

        sales_df = extract_invoice_data(sales_path)

        purchase_df = extract_invoice_data(purchase_path)

        # 8. Validate sales and purchase registers

        sales_df = validate_gst_register(
            sales_df,
            "sales"
        )

        purchase_df = validate_gst_register(
            purchase_df,
            "purchase"
        )

        # Reset indexes for duplicate detection

        sales_df = sales_df.reset_index(drop=True)

        purchase_df = purchase_df.reset_index(drop=True)

        # 9. Save extracted data

        save_extracted_gst_data(
            supabase,
            job_id,
            sales_document_id,
            sales_df,
            "sales"
        )

        save_extracted_gst_data(
            supabase,
            job_id,
            purchase_document_id,
            purchase_df,
            "purchase"
        )

        # 10. Prepare GST return

        result = prepare_gst_return(
            sales_df,
            purchase_df
        )

        # 11. Save exceptions

        save_gst_exceptions(
            supabase,
            job_id,
            result["exceptions"]
        )

        # 12. Save processing results

        save_gst_processing_result(
            supabase,
            job_id,
            result
        )

        # 13. Mark job completed

        supabase.table("processing_jobs").update({
            "status": "completed",
            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()
        }).eq("id", job_id).execute()

        # 14. Audit log

        insert_audit_log(
            supabase,
            user_id,
            "gst_return_preparation_completed",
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
                    "exception_type": "GST Processing Failure",
                    "description": str(error),
                    "severity": "high",
                    "is_resolved": False
                }).execute()

                insert_audit_log(
                    supabase,
                    user_id,
                    "gst_return_preparation_failed",
                    "processing_jobs",
                    job_id,
                    {
                        "error": str(error)
                    }
                )

            except Exception:
                pass

        raise

    finally:

        delete_temp_files(temp_paths)


@router.post("/prepare")
async def prepare_gst_return_api(
    sales_file: UploadFile = File(...),
    purchase_file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):

    try:

        return process_gst_files(
            sales_file,
            purchase_file,
            context
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_gst_report(
    sales_file: UploadFile = File(...),
    purchase_file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):

    report_path = None

    try:

        # Process both registers

        result = process_gst_files(
            sales_file,
            purchase_file,
            context
        )

        job_id = result["job_id"]

        supabase = context["supabase"]
        user_id = context["user"]["id"]
        access_token = context["access_token"]

        # Generate Excel report

        report = generate_gst_report(result)

        # Save report temporarily

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".xlsx"
        ) as temp_file:

            report_path = temp_file.name

            temp_file.write(
                report.getvalue()
            )

        # Upload report to Supabase Storage

        report_upload = upload_file(
            report_path,
            user_id,
            access_token,
            destination_path=(
                f"gst-return/{job_id}/"
                "gst_preparation_report.xlsx"
            )
        )

        # Save generated report metadata

        supabase.table("generated_reports").insert({
            "job_id": job_id,
            "report_name": "GST Preparation Report",
            "report_type": "xlsx",
            "storage_path": report_upload["storage_path"],
            "generated_by": user_id
        }).execute()

        # Audit log

        insert_audit_log(
            supabase,
            user_id,
            "gst_return_report_generated",
            "processing_jobs",
            job_id,
            {
                "storage_path": report_upload["storage_path"]
            }
        )

        report.seek(0)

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

    finally:

        if report_path and os.path.exists(report_path):
            os.remove(report_path)