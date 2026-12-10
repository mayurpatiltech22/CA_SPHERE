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

from .classification import classify_expenses
from .confidence import add_confidence_band
from .reports import expense_summary


router = APIRouter(
    prefix="/expense-classification",
    tags=["CA Co-Pilot: Expense Classification"]
)

MODULE_NAME = "expense_classification"
MODULE_TYPE = "copilot_expense_classification"


@router.post("/classify")
async def classify(
    file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    supabase = context["supabase"]
    user_id = context["user"]["id"]
    access_token = context["access_token"]

    job_id = None

    try:
        # 1. Create processing job
        job_id = create_copilot_job(
            supabase,
            user_id,
            "Expense Classification",
            MODULE_TYPE
        )

        # 2. Save original uploaded file
        document = save_copilot_upload(
            supabase,
            user_id,
            access_token,
            job_id,
            file,
            MODULE_NAME
        )

        # 3. Read and clean uploaded data
        file.file.seek(0)

        df = clean_columns(read_upload(file))

        if df.empty:
            raise HTTPException(
                status_code=422,
                detail="The uploaded expense file contains no records."
            )

        # 4. Validate required description column
        if "description" not in df.columns:
            raise HTTPException(
                status_code=422,
                detail="Required column 'description' was not found."
            )

        # 5. Save original extracted data
        original_records = json_safe(
            df.astype(object)
            .where(df.notna(), None)
            .to_dict(orient="records")
        )

        save_copilot_extracted_data(
            supabase,
            job_id,
            document["document_id"],
            MODULE_TYPE,
            original_records
        )

        # 6. Run existing classification logic
        result = add_confidence_band(
            classify_expenses(df)
        )

        summary = expense_summary(result)

        classified_records = json_safe(
            result.astype(object)
            .where(result.notna(), None)
            .to_dict(orient="records")
        )

        # 7. Prepare final analysis result
        final_result = {
            "summary": json_safe(summary),
            "records": classified_records
        }

        # 8. Save processing result
        save_copilot_result(
            supabase,
            job_id,
            MODULE_TYPE,
            final_result
        )

        # 9. Save low-confidence classifications as exceptions
        detected_exceptions = []

        review_rows = result[result["requires_review"] == True]

        for index, row in review_rows.iterrows():

            detected_exceptions.append({
                "exception_type": "low_confidence_expense_classification",
                "description": (
                    f"Expense classification requires manual review. "
                    f"Description: {str(row.get('description', 'N/A'))[:250]}. "
                    f"Suggested category: {row.get('suggested_category')}. "
                    f"Confidence: {row.get('confidence')}."
                ),
                "severity": "medium"
            })

        if detected_exceptions:
            save_copilot_exceptions(
                supabase,
                job_id,
                detected_exceptions
            )

        # 10. Complete job and record audit log
        complete_copilot_job(
            supabase,
            job_id,
            user_id,
            MODULE_NAME,
            {
                "document_id": document["document_id"],
                "total_rows": summary["total_rows"],
                "review_required": summary["review_required"],
                "exception_count": len(detected_exceptions)
            }
        )

        # 11. Preserve original API response structure
        return {
            "summary": summary,
            "records": result.fillna("").to_dict(orient="records")
        }

    except HTTPException as exc:

        if job_id:
            try:
                fail_copilot_job(
                    supabase,
                    job_id,
                    user_id,
                    MODULE_NAME,
                    exc.detail
                )
            except Exception as logging_error:
                print("Expense Classification failure logging error:", logging_error)

        raise

    except Exception as exc:

        print("Expense Classification error:", str(exc))

        if job_id:
            try:
                fail_copilot_job(
                    supabase,
                    job_id,
                    user_id,
                    MODULE_NAME,
                    str(exc)
                )
            except Exception as logging_error:
                print("Expense Classification failure logging error:", logging_error)

        raise HTTPException(
            status_code=400,
            detail="Expense Classification processing failed."
        )