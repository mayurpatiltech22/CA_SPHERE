from fastapi import APIRouter, UploadFile, File, HTTPException
from ..common import read_upload, clean_columns
from .classification import classify_expenses
from .confidence import add_confidence_band
from .reports import expense_summary

router = APIRouter(prefix="/expense-classification", tags=["CA Co-Pilot: Expense Classification"])

@router.post("/classify")
async def classify(file: UploadFile = File(...)):
    try:
        df = clean_columns(read_upload(file))
        result = add_confidence_band(classify_expenses(df))
        return {"summary": expense_summary(result),
                "records": result.fillna("").to_dict(orient="records")}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
