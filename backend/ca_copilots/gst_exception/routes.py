from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from shared.authentication import get_current_user_context

from ..common import read_upload, clean_columns
from ..persistence import (
    create_copilot_job,
    save_copilot_upload,
    save_copilot_extracted_data,
    save_copilot_result,
    save_copilot_exceptions,
    complete_copilot_job,
    fail_copilot_job,
    json_safe
)

from .reconciliation import reconcile_purchase_with_gstr2b
from .exception_detection import summarize_exceptions


router = APIRouter(
    prefix="/gst-exception",
    tags=["CA Co-Pilot: GST Exceptions"]
)

MODULE_NAME = "gst_exception"
MODULE_TYPE = "copilot_gst_exception"


@router.post("/reconcile")
async def reconcile(
    purchase_file: UploadFile = File(...),
    gstr2b_file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    supabase = context["supabase"]
    user_id = context["user"]["id"]
    access_token = context["access_token"]

    job_id = None

    try:
        job_id = create_copilot_job(
            supabase, user_id, "GST Exception", MODULE_TYPE
        )

        purchase_document = save_copilot_upload(
            supabase, user_id, access_token,
            job_id, purchase_file, MODULE_NAME
        )

        gstr2b_document = save_copilot_upload(
            supabase, user_id, access_token,
            job_id, gstr2b_file, MODULE_NAME
        )

        purchase_file.file.seek(0)
        gstr2b_file.file.seek(0)

        purchase = clean_columns(read_upload(purchase_file))
        gstr2b = clean_columns(read_upload(gstr2b_file))

        if purchase.empty or gstr2b.empty:
            raise HTTPException(
                status_code=422,
                detail="Both uploaded files must contain records."
            )

        save_copilot_extracted_data(
            supabase, job_id,
            purchase_document["document_id"],
            MODULE_TYPE,
            purchase.astype(object).where(
                purchase.notna(), None
            ).to_dict(orient="records")
        )

        save_copilot_extracted_data(
            supabase, job_id,
            gstr2b_document["document_id"],
            MODULE_TYPE,
            gstr2b.astype(object).where(
                gstr2b.notna(), None
            ).to_dict(orient="records")
        )

        result = reconcile_purchase_with_gstr2b(
            purchase, gstr2b
        )

        summary = summarize_exceptions(result)

        records = json_safe(
            result.astype(object).where(
                result.notna(), None
            ).to_dict(orient="records")
        )

        final_result = {
            "summary": json_safe(summary),
            "records": records
        }

        save_copilot_result(
            supabase, job_id, MODULE_TYPE, final_result
        )

        detected_exceptions = []

        for row in records:
            exception_type = row.get("exception")

            if exception_type != "matched":
                detected_exceptions.append({
                    "exception_type": str(exception_type),
                    "description": (
                        f"GST reconciliation exception: {exception_type}. "
                        f"GSTIN: {row.get('gstin')}; "
                        f"Invoice: {row.get('invoice_number')}."
                    ),
                    "severity": "high" if exception_type == "taxable_value_mismatch"
                    else "medium"
                })

        if detected_exceptions:
            save_copilot_exceptions(
                supabase, job_id, detected_exceptions
            )

        complete_copilot_job(
            supabase, job_id, user_id, MODULE_NAME,
            {
                "purchase_document_id": purchase_document["document_id"],
                "gstr2b_document_id": gstr2b_document["document_id"],
                "total_records": summary["total_records"],
                "requires_review": summary["requires_review"],
                "exception_count": len(detected_exceptions)
            }
        )

        return {
            "summary": summary,
            "records": result.fillna("").to_dict(orient="records")
        }

    except HTTPException as exc:
        if job_id:
            try:
                fail_copilot_job(
                    supabase, job_id, user_id, MODULE_NAME, exc.detail
                )
            except Exception as logging_error:
                print("GST failure logging error:", logging_error)
        raise

    except Exception as exc:
        print("GST Exception error:", str(exc))

        if job_id:
            try:
                fail_copilot_job(
                    supabase, job_id, user_id, MODULE_NAME, str(exc)
                )
            except Exception as logging_error:
                print("GST failure logging error:", logging_error)

        raise HTTPException(
            status_code=400,
            detail="GST Exception processing failed."
        )