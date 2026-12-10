from io import BytesIO
from datetime import datetime, timezone
import json
import os
import re
import tempfile

import pandas as pd

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from shared.authentication import get_current_user_context
from shared.storage import upload_file


router = APIRouter(
    prefix="/reports",
    tags=["CA Co-Pilot: Download Reports"]
)


# ==========================================
# MODULE CONFIGURATION
# ==========================================

ALLOWED_MODULES = {
    "ledger-analysis": {
        "name": "Ledger Analysis",
        "module_type": "copilot_ledger_analysis"
    },
    "expense-classification": {
        "name": "Expense Classification",
        "module_type": "copilot_expense_classification"
    },
    "gst-exception": {
        "name": "GST Exception",
        "module_type": "copilot_gst_exception"
    },
    "tax-computation": {
        "name": "Tax Computation",
        "module_type": "copilot_tax_computation"
    },
    "audit-risk": {
        "name": "Audit Risk",
        "module_type": "copilot_audit_risk"
    },
    "financial-analysis": {
        "name": "Financial Analysis",
        "module_type": "copilot_financial_analysis"
    }
}


class ReportRequest(BaseModel):
    result: dict = Field(default_factory=dict)


# ==========================================
# EXCEL HELPERS
# ==========================================

def safe_sheet_name(name):

    name = re.sub(
        r'[\[\]:*?/\\]',
        '_',
        str(name)
    )

    return name[:31] or "Report"


def safe_excel_value(value):

    if isinstance(value, (dict, list, tuple)):

        value = json.dumps(
            value,
            default=str,
            ensure_ascii=False
        )

    if value is None:
        return ""

    value = str(value)

    if value.startswith(("=", "+", "-", "@")):
        value = "'" + value

    return value


# ==========================================
# EXCEL REPORT GENERATOR
# ==========================================

def export_result_to_excel(module_name, result):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary_rows = []
        record_sheets = []

        def process_object(data, prefix=""):

            if isinstance(data, dict):

                for key, value in data.items():

                    current_key = (
                        f"{prefix}.{key}"
                        if prefix
                        else str(key)
                    )

                    if isinstance(value, list):

                        if value and all(
                            isinstance(x, dict)
                            for x in value
                        ):

                            record_sheets.append(
                                (current_key, value)
                            )

                        else:

                            summary_rows.append({
                                "Metric": current_key,
                                "Value": safe_excel_value(value)
                            })

                    elif isinstance(value, dict):

                        process_object(
                            value,
                            current_key
                        )

                    else:

                        summary_rows.append({
                            "Metric": current_key,
                            "Value": safe_excel_value(value)
                        })

            elif isinstance(data, list):

                if data and all(
                    isinstance(x, dict)
                    for x in data
                ):

                    record_sheets.append(
                        (prefix or "Records", data)
                    )

                else:

                    summary_rows.append({
                        "Metric": prefix or "Result",
                        "Value": safe_excel_value(data)
                    })

            else:

                summary_rows.append({
                    "Metric": prefix or "Result",
                    "Value": safe_excel_value(data)
                })

        process_object(result)

        if summary_rows:

            pd.DataFrame(summary_rows).to_excel(
                writer,
                sheet_name="Summary",
                index=False
            )

        used_names = {"Summary"}

        for sheet_name, records in record_sheets:

            base_name = safe_sheet_name(sheet_name)

            final_name = base_name
            counter = 1

            while final_name in used_names:

                suffix = f"_{counter}"

                final_name = (
                    base_name[:31 - len(suffix)]
                    + suffix
                )

                counter += 1

            used_names.add(final_name)

            df = pd.DataFrame(records)

            for column in df.columns:

                df[column] = df[column].apply(
                    safe_excel_value
                )

            df.to_excel(
                writer,
                sheet_name=final_name,
                index=False
            )

        if not summary_rows and not record_sheets:

            pd.DataFrame([{
                "Message": "No report data available"
            }]).to_excel(
                writer,
                sheet_name="Summary",
                index=False
            )

        # Worksheet formatting

        for worksheet in writer.book.worksheets:

            worksheet.freeze_panes = "A2"

            worksheet.auto_filter.ref = (
                worksheet.dimensions
            )

            for column_cells in worksheet.columns:

                max_length = 0

                column_letter = (
                    column_cells[0].column_letter
                )

                for cell in column_cells:

                    max_length = max(
                        max_length,
                        len(str(cell.value or ""))
                    )

                worksheet.column_dimensions[
                    column_letter
                ].width = min(
                    max(max_length + 2, 12),
                    45
                )

    output.seek(0)

    return output


# ==========================================
# DATABASE HELPERS
# ==========================================

def create_processing_job(
    supabase,
    user_id,
    module_name,
    module_type
):

    response = supabase.table(
        "processing_jobs"
    ).insert({

        "job_name": f"{module_name} Report Generation",

        "module_type": module_type,

        "status": "processing",

        "created_by": user_id

    }).execute()

    if not response.data:

        raise Exception(
            "Could not create Co-Pilot report job."
        )

    return response.data[0]["id"]


def save_processing_result(
    supabase,
    job_id,
    module_type,
    result
):

    supabase.table(
        "processing_results"
    ).insert({

        "job_id": job_id,

        "module_type": module_type,

        "feature_name": "copilot_report_generation",

        "result_data": result,

        "status": "completed"

    }).execute()


def insert_audit_log(
    supabase,
    user_id,
    action,
    entity_type,
    entity_id,
    details=None
):

    supabase.table(
        "audit_logs"
    ).insert({

        "user_id": user_id,

        "action": action,

        "entity_type": entity_type,

        "entity_id": entity_id,

        "details": details or {}

    }).execute()


# ==========================================
# REPORT DOWNLOAD + SUPABASE STORAGE
# ==========================================

@router.post("/{module_name}")
async def download_copilot_report(

    module_name: str,

    payload: ReportRequest,

    context: dict = Depends(
        get_current_user_context
    )

):

    # 1. Validate module

    if module_name not in ALLOWED_MODULES:

        raise HTTPException(
            status_code=404,
            detail="Unknown CA Co-Pilot report module"
        )

    if not payload.result:

        raise HTTPException(
            status_code=422,
            detail="No processing result provided"
        )

    module_config = ALLOWED_MODULES[module_name]

    module_title = module_config["name"]

    module_type = module_config["module_type"]

    supabase = context["supabase"]

    user_id = context["user"]["id"]

    access_token = context["access_token"]

    job_id = None

    report_path = None

    try:

        # 2. Create processing job

        job_id = create_processing_job(
            supabase,
            user_id,
            module_title,
            module_type
        )

        # 3. Save processing result

        save_processing_result(
            supabase,
            job_id,
            module_type,
            payload.result
        )

        # 4. Generate Excel report

        excel_file = export_result_to_excel(
            module_name,
            payload.result
        )

        filename = (
            f"{module_name}-report-"
            f"{datetime.now().strftime('%Y%m%d-%H%M%S')}.xlsx"
        )

        # 5. Save temporary report

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".xlsx"
        ) as temp_file:

            report_path = temp_file.name

            temp_file.write(
                excel_file.getvalue()
            )

        # 6. Upload report to Supabase Storage

        storage_result = upload_file(

            report_path,

            user_id,

            access_token,

            destination_path=(
                f"copilot-reports/{job_id}/{filename}"
            )

        )

        storage_path = storage_result["storage_path"]

        # 7. Save generated report metadata

        supabase.table(
            "generated_reports"
        ).insert({

            "job_id": job_id,

            "report_name": f"{module_title} Report",

            "report_type": "xlsx",

            "storage_path": storage_path,

            "generated_by": user_id

        }).execute()

        # 8. Mark processing job completed

        supabase.table(
            "processing_jobs"
        ).update({

            "status": "completed",

            "completed_at": datetime.now(
                timezone.utc
            ).isoformat()

        }).eq(
            "id",
            job_id
        ).execute()

        # 9. Audit log

        insert_audit_log(

            supabase,

            user_id,

            f"{module_name.replace('-', '_')}_report_generated",

            "processing_jobs",

            job_id,

            {

                "module": module_title,

                "storage_path": storage_path,

                "report_name": filename

            }

        )

        # 10. Return Excel report

        excel_file.seek(0)

        return StreamingResponse(

            excel_file,

            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            headers={

                "Content-Disposition":
                f'attachment; filename="{filename}"',

                "X-Processing-Job-ID": str(job_id)

            }

        )

    except Exception as error:

        # Mark failed job

        if job_id:

            try:

                supabase.table(
                    "processing_jobs"
                ).update({

                    "status": "failed",

                    "completed_at": datetime.now(
                        timezone.utc
                    ).isoformat()

                }).eq(
                    "id",
                    job_id
                ).execute()

                insert_audit_log(

                    supabase,

                    user_id,

                    f"{module_name.replace('-', '_')}_report_failed",

                    "processing_jobs",

                    job_id,

                    {

                        "error": str(error)

                    }

                )

            except Exception:

                pass

        raise HTTPException(

            status_code=500,

            detail=f"Co-Pilot report generation failed: {str(error)}"

        )

    finally:

        # Remove temporary report

        if report_path and os.path.exists(report_path):

            os.remove(report_path)