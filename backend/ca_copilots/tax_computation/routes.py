from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field

from shared.authentication import get_current_user_context

from ..persistence import (
    create_copilot_job,
    save_copilot_json_input,
    save_copilot_result,
    complete_copilot_job,
    fail_copilot_job,
    json_safe
)

from .deduction_calculation import calculate_deductions
from .tax_calculation import calculate_taxable_income, calculate_tax_from_slabs
from .reports import build_tax_working


router = APIRouter(
    prefix="/tax-computation",
    tags=["CA Co-Pilot: Tax Computation"]
)

MODULE_NAME = "tax_computation"
MODULE_TYPE = "copilot_tax_computation"


class TaxRequest(BaseModel):
    gross_income: float = Field(ge=0)
    deductions: dict[str, float] = Field(default_factory=dict)
    allowed_limits: dict[str, float] = Field(default_factory=dict)
    slabs: list[dict] | None = None


@router.post("/compute")
async def compute_tax(
    payload: TaxRequest,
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
            "Tax Computation",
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

        # 3. Calculate deductions
        deduction_result = calculate_deductions(
            payload.deductions,
            payload.allowed_limits
        )

        # 4. Calculate taxable income
        taxable = calculate_taxable_income(
            payload.gross_income,
            deduction_result["total_allowed_deductions"]
        )

        # 5. Calculate estimated tax if slabs are provided
        estimated = (
            calculate_tax_from_slabs(taxable, payload.slabs)
            if payload.slabs
            else None
        )

        # 6. Build existing tax working report
        result = build_tax_working(
            payload.gross_income,
            deduction_result,
            taxable,
            estimated
        )

        safe_result = json_safe(result)

        # 7. Save processing result
        save_copilot_result(
            supabase,
            job_id,
            MODULE_TYPE,
            safe_result
        )

        # 8. Complete job and audit
        complete_copilot_job(
            supabase,
            job_id,
            user_id,
            MODULE_NAME,
            {
                "gross_income": payload.gross_income,
                "taxable_income": taxable,
                "estimated_tax": estimated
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
                print("Tax Computation failure logging error:", logging_error)

        raise

    except Exception as exc:
        print("Tax Computation error:", str(exc))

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
                print("Tax Computation failure logging error:", logging_error)

        raise HTTPException(
            status_code=400,
            detail="Tax Computation processing failed."
        )