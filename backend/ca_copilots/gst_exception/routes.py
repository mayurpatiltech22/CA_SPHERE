from fastapi import APIRouter, UploadFile, File, HTTPException
from ..common import read_upload, clean_columns
from .reconciliation import reconcile_purchase_with_gstr2b
from .exception_detection import summarize_exceptions

router = APIRouter(prefix="/gst-exception", tags=["CA Co-Pilot: GST Exceptions"])

@router.post("/reconcile")
async def reconcile(purchase_file: UploadFile = File(...), gstr2b_file: UploadFile = File(...)):
    try:
        purchase = clean_columns(read_upload(purchase_file))
        gstr2b = clean_columns(read_upload(gstr2b_file))
        result = reconcile_purchase_with_gstr2b(purchase, gstr2b)
        return {"summary": summarize_exceptions(result),
                "records": result.fillna("").to_dict(orient="records")}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
