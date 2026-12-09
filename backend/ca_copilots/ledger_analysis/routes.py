from fastapi import APIRouter, UploadFile, File, HTTPException
from .extraction import extract_ledger
from .validation import validate_ledger
from .analysis import summarize_ledger
from .anomaly_detection import detect_ledger_anomalies

router = APIRouter(prefix="/ledger-analysis", tags=["CA Co-Pilot: Ledger Analysis"])

@router.post("/analyze")
async def analyze_ledger(file: UploadFile = File(...)):
    try:
        df = extract_ledger(file)
        validation = validate_ledger(df)
        if not validation["valid"]:
            raise HTTPException(status_code=422, detail=validation["errors"])
        return {"validation": validation,
                "summary": summarize_ledger(df),
                "anomalies": detect_ledger_anomalies(df)}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
