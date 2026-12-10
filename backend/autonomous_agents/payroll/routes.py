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

from .employee_data import (
    load_employee_data,
    validate_employee_data
)

from .salary_calculation import calculate_gross_salary

from .deductions import calculate_deductions

from .payslip import generate_payslip_report

from ..invoice_processing.upload import (
    save_uploaded_file,
    delete_temp_files
)

from shared.authentication import get_current_user_context

from shared.storage import upload_file


router = APIRouter()

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


# --------------------------------------------------
# AUDIT LOG
# --------------------------------------------------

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


# --------------------------------------------------
# CREATE PROCESSING JOB
# --------------------------------------------------

def create_processing_job(supabase, user_id):

    response = supabase.table("processing_jobs").insert({

        "job_name": "Payroll Processing",

        "module_type": "payroll",

        "status": "processing",

        "created_by": user_id

    }).execute()

    if not response.data:

        raise Exception("Could not create payroll processing job.")

    return response.data[0]["id"]


# --------------------------------------------------
# SAVE DOCUMENT METADATA
# --------------------------------------------------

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

        raise Exception("Could not save payroll document metadata.")

    return response.data[0]["id"]


# --------------------------------------------------
# SAVE EXTRACTED PAYROLL DATA
# --------------------------------------------------

def save_extracted_payroll_data(
    supabase,
    job_id,
    document_id,
    df
):

    records = json.loads(
        df.to_json(orient="records", date_format="iso")
    )

    supabase.table("extracted_data").insert({

        "document_id": document_id,

        "job_id": job_id,

        "extraction_type": "payroll_employee_register",

        "extracted_content": {

            "row_count": len(records),

            "records": records

        }

    }).execute()


# --------------------------------------------------
# PROCESS PAYROLL FILE
# --------------------------------------------------

def process_payroll_file(file_path):

    df = load_employee_data(file_path)

    df = validate_employee_data(df)

    df = calculate_gross_salary(df)

    df = calculate_deductions(df)

    return df


# --------------------------------------------------
# SAVE PAYROLL PROCESSING RESULTS
# --------------------------------------------------

def save_payroll_processing_result(
    supabase,
    job_id,
    df,
    summary
):

    records = json.loads(
        df.to_json(orient="records")
    )

    supabase.table("processing_results").insert({

        "job_id": job_id,

        "module_type": "payroll",

        "feature_name": "payroll_processing",

        "result_data": {

            "summary": summary,

            "employee_payroll": records

        },

        "status": "completed"

    }).execute()


# --------------------------------------------------
# SAVE PAYROLL EXCEPTION
# --------------------------------------------------

def save_payroll_failure(
    supabase,
    user_id,
    job_id,
    error
):

    try:

        supabase.table("processing_jobs").update({

            "status": "failed",

            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()

        }).eq("id", job_id).execute()

        supabase.table("exceptions").insert({

            "job_id": job_id,

            "exception_type": "Payroll Processing Failure",

            "description": str(error),

            "severity": "high",

            "is_resolved": False

        }).execute()

        insert_audit_log(

            supabase,

            user_id,

            "payroll_processing_failed",

            "processing_jobs",

            job_id,

            {"error": str(error)}

        )

    except Exception:

        pass


# --------------------------------------------------
# COMPLETE PAYROLL PROCESSING WORKFLOW
# --------------------------------------------------

def execute_payroll_processing(employee_file, context):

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

        # 2. Save uploaded employee file temporarily

        file_path = save_uploaded_file(
            employee_file,
            ALLOWED_EXTENSIONS
        )

        temp_paths.append(file_path)

        # 3. Upload file to private Supabase Storage

        extension = os.path.splitext(
            employee_file.filename or ""
        )[1].lower()

        storage_result = upload_file(

            file_path,

            user_id,

            access_token,

            destination_path=(
                f"payroll/{job_id}/employee_register{extension}"
            )

        )

        # 4. Save uploaded document metadata

        document_id = save_uploaded_document(

            supabase,

            user_id,

            job_id,

            employee_file.filename or "employee_register",

            file_path,

            storage_result["storage_path"]

        )

        # 5. Run existing payroll calculations

        df = process_payroll_file(file_path)

        # 6. Save extracted employee data

        save_extracted_payroll_data(

            supabase,

            job_id,

            document_id,

            df

        )

        # 7. Generate payroll summary

        summary = {

            "total_employees": int(len(df)),

            "total_gross_salary": round(
                float(df["gross_salary"].sum()), 2
            ),

            "total_pf": round(
                float(df["employee_pf"].sum()), 2
            ),

            "total_professional_tax": round(
                float(df["professional_tax"].sum()), 2
            ),

            "total_tds": round(
                float(df["tds"].sum()), 2
            ),

            "total_deductions": round(
                float(df["total_deductions"].sum()), 2
            ),

            "total_net_salary": round(
                float(df["net_salary"].sum()), 2
            )

        }

        # 8. Save processing results

        save_payroll_processing_result(

            supabase,

            job_id,

            df,

            summary

        )

        # 9. Mark job completed

        supabase.table("processing_jobs").update({

            "status": "completed",

            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()

        }).eq("id", job_id).execute()

        # 10. Record audit event

        insert_audit_log(

            supabase,

            user_id,

            "payroll_processing_completed",

            "processing_jobs",

            job_id,

            {"summary": summary}

        )

        return {

            "status": "success",

            "message": "Payroll processed successfully",

            "job_id": job_id,

            "summary": summary

        }, df

    except Exception as error:

        if job_id:

            save_payroll_failure(

                supabase,

                user_id,

                job_id,

                error

            )

        raise

    finally:

        delete_temp_files(temp_paths)


# --------------------------------------------------
# PAYROLL PROCESS API
# --------------------------------------------------

@router.post("/payroll/process")

async def process_payroll(

    employee_file: UploadFile = File(...),

    context: dict = Depends(get_current_user_context)

):

    try:

        result, df = execute_payroll_processing(

            employee_file,

            context

        )

        return result

    except Exception as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )


# --------------------------------------------------
# PAYROLL REPORT API
# --------------------------------------------------

@router.post("/payroll/download-report")

async def download_payroll_report(

    employee_file: UploadFile = File(...),

    context: dict = Depends(get_current_user_context)

):

    report_path = None

    try:

        # 1. Process payroll

        result, df = execute_payroll_processing(

            employee_file,

            context

        )

        job_id = result["job_id"]

        supabase = context["supabase"]

        user_id = context["user"]["id"]

        access_token = context["access_token"]

        # 2. Generate Excel report

        report = generate_payslip_report(df)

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

                f"payroll/{job_id}/payroll_report.xlsx"

            )

        )

        # 5. Save generated report metadata

        supabase.table("generated_reports").insert({

            "job_id": job_id,

            "report_name": "Payroll Report",

            "report_type": "xlsx",

            "storage_path": report_upload["storage_path"],

            "generated_by": user_id

        }).execute()

        # 6. Audit log

        insert_audit_log(

            supabase,

            user_id,

            "payroll_report_generated",

            "processing_jobs",

            job_id,

            {

                "storage_path": report_upload["storage_path"]

            }

        )

        # 7. Return downloadable report

        report.seek(0)

        return StreamingResponse(

            report,

            media_type=(

                "application/vnd.openxmlformats-officedocument."

                "spreadsheetml.sheet"

            ),

            headers={

                "Content-Disposition":

                "attachment; filename=payroll_report.xlsx"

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