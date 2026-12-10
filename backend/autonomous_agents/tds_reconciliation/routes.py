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

from ..invoice_processing.upload import (
    save_uploaded_file,
    delete_temp_files
)

from .extraction import extract_tds_data
from .validation import validate_tds_data
from .reconciliation import reconcile_tds
from .reports import generate_tds_report

from shared.authentication import get_current_user_context
from shared.storage import upload_file


router = APIRouter(
    prefix="/tds-reconciliation",
    tags=["TDS Reconciliation Agent"]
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
        "job_name": "TDS Reconciliation",
        "module_type": "tds_reconciliation",
        "status": "processing",
        "created_by": user_id
    }).execute()

    if not response.data:
        raise Exception("Could not create TDS processing job.")

    return response.data[0]["id"]


def save_uploaded_document(
    supabase,
    user_id,
    job_id,
    file_name,
    file_path,
    storage_path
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
        raise Exception("Could not save TDS document metadata.")

    return response.data[0]["id"]


def save_extracted_tds_data(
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
        "extraction_type": register_type,
        "extracted_content": {
            "row_count": len(records),
            "records": records
        }
    }).execute()


def save_tds_exceptions(
    supabase,
    job_id,
    result
):

    # Save reconciliation exceptions

    for exception in result["exceptions"]:

        supabase.table("exceptions").insert({
            "job_id": job_id,
            "exception_type": exception["issue"],
            "description": (
                f"PAN: {exception['pan']} | "
                f"Section: {exception['section']} | "
                f"Quarter: {exception['quarter']} | "
                f"Company TDS: {exception['company_tds']} | "
                f"Reference TDS: {exception['reference_tds']}"
            ),
            "severity": "medium",
            "is_resolved": False
        }).execute()

    # Save records missing from company register

    for missing in result["missing_in_company"]:

        supabase.table("exceptions").insert({
            "job_id": job_id,
            "exception_type": missing["issue"],
            "description": (
                f"PAN: {missing['pan']} | "
                f"Section: {missing['section']} | "
                f"Financial Year: {missing['financial_year']} | "
                f"Quarter: {missing['quarter']} | "
                f"TDS Amount: {missing['tds_amount']}"
            ),
            "severity": "medium",
            "is_resolved": False
        }).execute()


def save_tds_processing_result(
    supabase,
    job_id,
    result
):

    supabase.table("processing_results").insert({
        "job_id": job_id,
        "module_type": "tds_reconciliation",
        "feature_name": "tds_reconciliation",
        "result_data": result,
        "status": "completed"
    }).execute()


def process_tds_files(
    company_file,
    reference_file,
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

        # 2. Save company register temporarily

        company_path = save_uploaded_file(
            company_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(company_path)

        # 3. Save reference register temporarily

        reference_path = save_uploaded_file(
            reference_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(reference_path)

        # 4. Upload company register

        company_extension = os.path.splitext(
            company_file.filename or ""
        )[1].lower()

        company_storage = upload_file(
            company_path,
            user_id,
            access_token,
            destination_path=(
                f"tds-reconciliation/{job_id}/"
                f"company_register{company_extension}"
            )
        )

        # 5. Upload reference register

        reference_extension = os.path.splitext(
            reference_file.filename or ""
        )[1].lower()

        reference_storage = upload_file(
            reference_path,
            user_id,
            access_token,
            destination_path=(
                f"tds-reconciliation/{job_id}/"
                f"reference_register{reference_extension}"
            )
        )

        # 6. Save document metadata

        company_document_id = save_uploaded_document(
            supabase,
            user_id,
            job_id,
            company_file.filename or "company_register",
            company_path,
            company_storage["storage_path"]
        )

        reference_document_id = save_uploaded_document(
            supabase,
            user_id,
            job_id,
            reference_file.filename or "reference_register",
            reference_path,
            reference_storage["storage_path"]
        )

        # 7. Extract records

        company_df = extract_tds_data(company_path)

        reference_df = extract_tds_data(reference_path)

        # 8. Validate records

        company_df = validate_tds_data(
            company_df,
            "Company TDS Register"
        )

        reference_df = validate_tds_data(
            reference_df,
            "Reference TDS Register"
        )

        # 9. Reset indexes

        company_df = company_df.reset_index(drop=True)

        reference_df = reference_df.reset_index(drop=True)

        # 10. Save extracted data

        save_extracted_tds_data(
            supabase,
            job_id,
            company_document_id,
            company_df,
            "company_tds_register"
        )

        save_extracted_tds_data(
            supabase,
            job_id,
            reference_document_id,
            reference_df,
            "reference_tds_register"
        )

        # 11. Perform TDS reconciliation

        result = reconcile_tds(
            company_df,
            reference_df
        )

        # 12. Save exceptions

        save_tds_exceptions(
            supabase,
            job_id,
            result
        )

        # 13. Save processing results

        save_tds_processing_result(
            supabase,
            job_id,
            result
        )

        # 14. Mark job completed

        supabase.table("processing_jobs").update({
            "status": "completed",
            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()
        }).eq("id", job_id).execute()

        # 15. Insert audit log

        insert_audit_log(
            supabase,
            user_id,
            "tds_reconciliation_completed",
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
                    "exception_type": "TDS Processing Failure",
                    "description": str(error),
                    "severity": "high",
                    "is_resolved": False
                }).execute()

                insert_audit_log(
                    supabase,
                    user_id,
                    "tds_reconciliation_failed",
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


@router.post("/reconcile")
async def reconcile_tds_api(
    company_file: UploadFile = File(...),
    reference_file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):

    try:

        return process_tds_files(
            company_file,
            reference_file,
            context
        )

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/download-report")
async def download_tds_report(
    company_file: UploadFile = File(...),
    reference_file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):

    report_path = None

    try:

        # Process TDS files

        result = process_tds_files(
            company_file,
            reference_file,
            context
        )

        job_id = result["job_id"]

        supabase = context["supabase"]
        user_id = context["user"]["id"]
        access_token = context["access_token"]

        # Generate Excel report

        report = generate_tds_report(result)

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
                f"tds-reconciliation/{job_id}/"
                "tds_reconciliation_report.xlsx"
            )
        )

        # Save generated report metadata

        supabase.table("generated_reports").insert({
            "job_id": job_id,
            "report_name": "TDS Reconciliation Report",
            "report_type": "xlsx",
            "storage_path": report_upload["storage_path"],
            "generated_by": user_id
        }).execute()

        # Audit log

        insert_audit_log(
            supabase,
            user_id,
            "tds_reconciliation_report_generated",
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
                "attachment; filename=tds_reconciliation_report.xlsx"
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