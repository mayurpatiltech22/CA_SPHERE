from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from shared.authentication import get_current_user_context

from ..persistence import (
    create_copilot_job,
    save_copilot_json_input,
    save_copilot_result,
    complete_copilot_job,
    fail_copilot_job,
    json_safe
)

from .ratio_analysis import calculate_ratios
from .ai_explanation import explain_ratios
from .reports import financial_analysis_report


router = APIRouter(
    prefix="/financial-analysis",
    tags=["CA Co-Pilot: Financial Analysis"]
)

MODULE_NAME = "financial_analysis"
MODULE_TYPE = "copilot_financial_analysis"


class FinancialData(BaseModel):
    values: dict[str, float]


@router.post("/ratios")
async def ratios(
    payload: FinancialData,
    context: dict = Depends(get_current_user_context)
):
    supabase = context["supabase"]
    user_id = context["user"]["id"]

    job_id = None

    try:
        # 1. Create processing job
        job_id = create_copilot_job(
            supabase,
            user_id,
            "Financial Analysis",
            MODULE_TYPE
        )

        # 2. Save original JSON input
        input_data = (
            payload.model_dump()
            if hasattr(payload, "model_dump")
            else payload.dict()
        )

        save_copilot_json_input(
            supabase,
            job_id,
            MODULE_TYPE,
            input_data
        )

        # 3. Calculate financial ratios
        calculated = calculate_ratios(
            payload.values
        )

        # 4. Generate existing financial analysis report
        result = financial_analysis_report(
            calculated
        )

        safe_result = json_safe(result)

        # 5. Save processing result
        save_copilot_result(
            supabase,
            job_id,
            MODULE_TYPE,
            safe_result
        )

        # 6. Complete job and audit
        complete_copilot_job(
            supabase,
            job_id,
            user_id,
            MODULE_NAME,
            {
                "ratio_count": len(calculated),
                "status": "completed"
            }
        )

        return result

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
                print("Financial Analysis failure logging error:", logging_error)

        raise

    except Exception as exc:
        print("Financial Analysis error:", str(exc))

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
                print("Financial Analysis failure logging error:", logging_error)

        raise HTTPException(
            status_code=400,
            detail="Financial Analysis processing failed."
        )