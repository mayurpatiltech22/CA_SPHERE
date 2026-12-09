from fastapi import APIRouter, UploadFile, File, HTTPException
from ..common import read_upload, clean_columns
from .risk_detection import detect_risk_indicators
from .anomaly_detection import detect_duplicates
from .risk_scoring import score_findings
from .reports import audit_risk_summary

router = APIRouter(prefix="/audit-risk", tags=["CA Co-Pilot: Audit Risk"])

@router.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    try:
        df = clean_columns(read_upload(file))
        findings = detect_risk_indicators(df)
        findings.extend({"risk": "possible_duplicate", "row_data": row} for row in detect_duplicates(df))
        return audit_risk_summary(score_findings(findings))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
