from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from .ratio_analysis import calculate_ratios
from .ai_explanation import explain_ratios
from .reports import financial_analysis_report

router = APIRouter(prefix="/financial-analysis", tags=["CA Co-Pilot: Financial Analysis"])

class FinancialData(BaseModel):
    values: dict[str, float]

@router.post("/ratios")
async def ratios(payload: FinancialData):
    try:
        calculated = calculate_ratios(payload.values)
        return financial_analysis_report(calculated)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
