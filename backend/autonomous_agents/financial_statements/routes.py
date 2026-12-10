import os
import json
import tempfile

from datetime import datetime, timezone
from typing import Optional

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)

from fastapi.responses import StreamingResponse

from .trial_balance import (
    load_trial_balance,
    validate_trial_balance,
    check_trial_balance
)

from .adjustments import (
    load_adjustments,
    apply_adjustments
)

from .profit_loss import generate_profit_loss

from .balance_sheet import generate_balance_sheet

from .cash_flow import generate_cash_flow_notes

from .reports import generate_financial_report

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

        "job_name": "Financial Statements Generation",

        "module_type": "financial_statements",

        "status": "processing",

        "created_by": user_id

    }).execute()

    if not response.data:

        raise Exception(
            "Could not create financial statements processing job."
        )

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

        raise Exception(
            "Could not save financial document metadata."
        )

    return response.data[0]["id"]


# --------------------------------------------------
# SAVE EXTRACTED DATA
# --------------------------------------------------

def save_extracted_data(
    supabase,
    job_id,
    document_id,
    df,
    extraction_type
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

        "extraction_type": extraction_type,

        "extracted_content": {

            "row_count": len(records),

            "records": records

        }

    }).execute()


# --------------------------------------------------
# SERIALIZE DATAFRAME
# --------------------------------------------------

def dataframe_to_records(df):

    return json.loads(
        df.to_json(
            orient="records",
            date_format="iso"
        )
    )


# --------------------------------------------------
# PROCESS FINANCIAL STATEMENTS
# --------------------------------------------------

def process_financial_statements(
    trial_balance_path,
    adjustments_path=None
):

    # Load and validate Trial Balance

    original_tb = load_trial_balance(
        trial_balance_path
    )

    original_tb = validate_trial_balance(
        original_tb
    )

    original_check = check_trial_balance(
        original_tb
    )

    if not original_check["is_balanced"]:

        raise ValueError(
            "Original Trial Balance is not balanced. "
            f"Debit: {original_check['total_debit']}, "
            f"Credit: {original_check['total_credit']}"
        )

    # Load optional adjustments

    adjustments = None

    if adjustments_path:

        adjustments = load_adjustments(
            adjustments_path
        )

    # Apply adjustments

    adjusted_tb = apply_adjustments(
        original_tb,
        adjustments
    )

    adjusted_check = {

        "total_debit": float(
            adjusted_tb["adjusted_debit"].sum()
        ),

        "total_credit": float(
            adjusted_tb["adjusted_credit"].sum()
        )

    }

    adjusted_check["is_balanced"] = abs(

        adjusted_check["total_debit"]
        - adjusted_check["total_credit"]

    ) < 0.01

    if not adjusted_check["is_balanced"]:

        raise ValueError(
            "Adjusted Trial Balance is not balanced."
        )

    # Generate Profit and Loss

    profit_loss = generate_profit_loss(
        adjusted_tb
    )

    # Generate Balance Sheet

    balance_sheet = generate_balance_sheet(
        adjusted_tb,
        profit_loss["net_profit"]
    )

    # Generate Cash Flow Notes

    cash_flow = generate_cash_flow_notes()

    return {

        "original_tb": original_tb,

        "adjusted_tb": adjusted_tb,

        "original_check": original_check,

        "adjusted_check": adjusted_check,

        "profit_loss": profit_loss,

        "balance_sheet": balance_sheet,

        "cash_flow": cash_flow

    }


# --------------------------------------------------
# SAVE PROCESSING RESULTS
# --------------------------------------------------

def save_financial_processing_result(
    supabase,
    job_id,
    result
):

    financial_data = {

        "original_trial_balance": dataframe_to_records(
            result["original_tb"]
        ),

        "adjusted_trial_balance": dataframe_to_records(
            result["adjusted_tb"]
        ),

        "original_check": result["original_check"],

        "adjusted_check": result["adjusted_check"],

        "profit_loss": {

            "income": dataframe_to_records(
                result["profit_loss"]["income"]
            ),

            "expenses": dataframe_to_records(
                result["profit_loss"]["expenses"]
            ),

            "total_revenue": result["profit_loss"]["total_revenue"],

            "total_expenses": result["profit_loss"]["total_expenses"],

            "net_profit": result["profit_loss"]["net_profit"]

        },

        "balance_sheet": {

            "assets": dataframe_to_records(
                result["balance_sheet"]["assets"]
            ),

            "liabilities": dataframe_to_records(
                result["balance_sheet"]["liabilities"]
            ),

            "equity": dataframe_to_records(
                result["balance_sheet"]["equity"]
            ),

            "total_assets": result["balance_sheet"]["total_assets"],

            "total_liabilities": result["balance_sheet"]["total_liabilities"],

            "total_equity": result["balance_sheet"]["total_equity"],

            "difference": result["balance_sheet"]["difference"],

            "is_balanced": result["balance_sheet"]["is_balanced"]

        },

        "cash_flow_notes": dataframe_to_records(
            result["cash_flow"]
        )

    }

    supabase.table("processing_results").insert({

        "job_id": job_id,

        "module_type": "financial_statements",

        "feature_name": "financial_statements_generation",

        "result_data": financial_data,

        "status": "completed"

    }).execute()


# --------------------------------------------------
# COMPLETE PROCESSING WORKFLOW
# --------------------------------------------------

def execute_financial_processing(
    trial_balance_file,
    adjustments_file,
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

        # 2. Save Trial Balance temporarily

        trial_balance_path = save_uploaded_file(

            trial_balance_file,

            ALLOWED_EXTENSIONS

        )

        temp_paths.append(trial_balance_path)

        # 3. Upload Trial Balance to Supabase Storage

        trial_extension = os.path.splitext(
            trial_balance_file.filename or ""
        )[1].lower()

        trial_storage = upload_file(

            trial_balance_path,

            user_id,

            access_token,

            destination_path=(
                f"financial-statements/{job_id}/trial_balance{trial_extension}"
            )

        )

        # 4. Save Trial Balance metadata

        trial_document_id = save_uploaded_document(

            supabase,

            user_id,

            job_id,

            trial_balance_file.filename or "trial_balance",

            trial_balance_path,

            trial_storage["storage_path"]

        )

        # 5. Process optional adjustments

        adjustments_path = None

        adjustments_document_id = None

        if adjustments_file:

            adjustments_path = save_uploaded_file(

                adjustments_file,

                ALLOWED_EXTENSIONS

            )

            temp_paths.append(adjustments_path)

            adjustment_extension = os.path.splitext(
                adjustments_file.filename or ""
            )[1].lower()

            adjustment_storage = upload_file(

                adjustments_path,

                user_id,

                access_token,

                destination_path=(
                    f"financial-statements/{job_id}/adjustments{adjustment_extension}"
                )

            )

            adjustments_document_id = save_uploaded_document(

                supabase,

                user_id,

                job_id,

                adjustments_file.filename or "adjustments",

                adjustments_path,

                adjustment_storage["storage_path"]

            )

        # 6. Run financial statement calculations

        result = process_financial_statements(

            trial_balance_path,

            adjustments_path

        )

        # 7. Save extracted Trial Balance

        save_extracted_data(

            supabase,

            job_id,

            trial_document_id,

            result["original_tb"],

            "trial_balance"

        )

        # 8. Save extracted Adjustments

        if adjustments_path and adjustments_document_id:

            adjustment_df = load_adjustments(
                adjustments_path
            )

            save_extracted_data(

                supabase,

                job_id,

                adjustments_document_id,

                adjustment_df,

                "financial_adjustments"

            )

        # 9. Save processing results

        save_financial_processing_result(

            supabase,

            job_id,

            result

        )

        # 10. Mark processing job completed

        supabase.table("processing_jobs").update({

            "status": "completed",

            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()

        }).eq("id", job_id).execute()

        # 11. Audit log

        insert_audit_log(

            supabase,

            user_id,

            "financial_statements_generated",

            "processing_jobs",

            job_id,

            {

                "profit_and_loss": {

                    "net_profit": result["profit_loss"]["net_profit"],

                    "total_revenue": result["profit_loss"]["total_revenue"],

                    "total_expenses": result["profit_loss"]["total_expenses"]

                },

                "balance_sheet": {

                    "is_balanced": result["balance_sheet"]["is_balanced"]

                }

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

                    "exception_type": "Financial Statements Processing Failure",

                    "description": str(error),

                    "severity": "high",

                    "is_resolved": False

                }).execute()

                insert_audit_log(

                    supabase,

                    user_id,

                    "financial_statements_failed",

                    "processing_jobs",

                    job_id,

                    {"error": str(error)}

                )

            except Exception:

                pass

        raise

    finally:

        delete_temp_files(temp_paths)


# --------------------------------------------------
# GENERATE FINANCIAL STATEMENTS API
# --------------------------------------------------

@router.post("/financial-statements/generate")

async def generate_statements(

    trial_balance_file: UploadFile = File(...),

    adjustments_file: Optional[UploadFile] = File(None),

    context: dict = Depends(get_current_user_context)

):

    try:

        result = execute_financial_processing(

            trial_balance_file,

            adjustments_file,

            context

        )

        return {

            "status": "success",

            "message": "Financial statements generated successfully",

            "job_id": result["job_id"],

            "trial_balance": result["original_check"],

            "adjusted_trial_balance": result["adjusted_check"],

            "profit_and_loss": {

                "total_revenue": result["profit_loss"]["total_revenue"],

                "total_expenses": result["profit_loss"]["total_expenses"],

                "net_profit": result["profit_loss"]["net_profit"]

            },

            "balance_sheet": {

                "total_assets": result["balance_sheet"]["total_assets"],

                "total_liabilities": result["balance_sheet"]["total_liabilities"],

                "total_equity": result["balance_sheet"]["total_equity"],

                "difference": result["balance_sheet"]["difference"],

                "is_balanced": result["balance_sheet"]["is_balanced"]

            },

            "cash_flow": (

                "Detailed cash flow statement requires "

                "additional financial data."

            )

        }

    except Exception as error:

        raise HTTPException(

            status_code=400,

            detail=str(error)

        )


# --------------------------------------------------
# DOWNLOAD FINANCIAL REPORT API
# --------------------------------------------------

@router.post("/financial-statements/download-report")

async def download_financial_report(

    trial_balance_file: UploadFile = File(...),

    adjustments_file: Optional[UploadFile] = File(None),

    context: dict = Depends(get_current_user_context)

):

    report_path = None

    try:

        # 1. Process financial statements

        result = execute_financial_processing(

            trial_balance_file,

            adjustments_file,

            context

        )

        job_id = result["job_id"]

        supabase = context["supabase"]

        user_id = context["user"]["id"]

        access_token = context["access_token"]

        # 2. Generate Excel report

        report = generate_financial_report(

            result["original_tb"],

            result["adjusted_tb"],

            result["profit_loss"],

            result["balance_sheet"],

            result["cash_flow"]

        )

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

                f"financial-statements/{job_id}/financial_statements.xlsx"

            )

        )

        # 5. Save report metadata

        supabase.table("generated_reports").insert({

            "job_id": job_id,

            "report_name": "Financial Statements Report",

            "report_type": "xlsx",

            "storage_path": report_upload["storage_path"],

            "generated_by": user_id

        }).execute()

        # 6. Audit log

        insert_audit_log(

            supabase,

            user_id,

            "financial_statements_report_generated",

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

                "attachment; filename=financial_statements.xlsx"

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