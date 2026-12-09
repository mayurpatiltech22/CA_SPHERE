from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from .deduction_calculation import calculate_deductions
from .tax_calculation import calculate_taxable_income, calculate_tax_from_slabs
from .reports import build_tax_working

router = APIRouter(prefix="/tax-computation", tags=["CA Co-Pilot: Tax Computation"])

class TaxRequest(BaseModel):
    gross_income: float = Field(ge=0)
    deductions: dict[str, float] = {}
    allowed_limits: dict[str, float] = {}
    slabs: list[dict] | None = None

@router.post("/compute")
async def compute_tax(payload: TaxRequest):
    try:
        deduction_result = calculate_deductions(payload.deductions, payload.allowed_limits)
        taxable = calculate_taxable_income(payload.gross_income, deduction_result["total_allowed_deductions"])
        estimated = calculate_tax_from_slabs(taxable, payload.slabs) if payload.slabs else None
        return build_tax_working(payload.gross_income, deduction_result, taxable, estimated)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
