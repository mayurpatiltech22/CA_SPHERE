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

from .risk_detection import detect_risk_indicators
from .anomaly_detection import detect_duplicates
from .risk_scoring import score_findings
from .reports import audit_risk_summary


router = APIRouter(
    prefix="/audit-risk",
    tags=["CA Co-Pilot: Audit Risk"]
)

MODULE_NAME = "audit_risk"
MODULE_TYPE = "copilot_audit_risk"


@router.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    supabase = context["supabase"]
    user_id = context["user"]["id"]
    access_token = context["access_token"]

    job_id = None

    try:
        job_id = create_copilot_job(
            supabase, user_id, "Audit Risk", MODULE_TYPE
        )

        document = save_copilot_upload(
            supabase, user_id, access_token,
            job_id, file, MODULE_NAME
        )

        file.file.seek(0)

        df = clean_columns(read_upload(file))

        if df.empty:
            raise HTTPException(
                status_code=422,
                detail="The uploaded audit file contains no records."
            )

        original_records = json_safe(
            df.astype(object).where(
                df.notna(), None
            ).to_dict(orient="records")
        )

        save_copilot_extracted_data(
            supabase, job_id,
            document["document_id"],
            MODULE_TYPE,
            original_records
        )

        findings = detect_risk_indicators(df)

        findings.extend(
            {
                "risk": "possible_duplicate",
                "row_data": row
            }
            for row in detect_duplicates(df)
        )

        scored_findings = score_findings(findings)

        result = audit_risk_summary(scored_findings)

        safe_result = json_safe(result)

        save_copilot_result(
            supabase, job_id, MODULE_TYPE, safe_result
        )

        detected_exceptions = []

        for finding in safe_result["findings"]:
            detected_exceptions.append({
                "exception_type": finding.get("risk", "audit_risk"),
                "description": (
                    "Audit risk identified: "
                    + str(finding)[:900]
                ),
                "severity": finding.get("risk_level", "medium")
            })

        if detected_exceptions:
            save_copilot_exceptions(
                supabase, job_id, detected_exceptions
            )

        complete_copilot_job(
            supabase, job_id, user_id, MODULE_NAME,
            {
                "document_id": document["document_id"],
                "total_findings": result["total_findings"],
                "high_risk": result["high"],
                "medium_risk": result["medium"]
            }
        )

        return result

    except HTTPException as exc:
        if job_id:
            try:
                fail_copilot_job(
                    supabase, job_id, user_id, MODULE_NAME, exc.detail
                )
            except Exception as logging_error:
                print("Audit Risk failure logging error:", logging_error)
        raise

    except Exception as exc:
        print("Audit Risk error:", str(exc))

        if job_id:
            try:
                fail_copilot_job(
                    supabase, job_id, user_id, MODULE_NAME, str(exc)
                )
            except Exception as logging_error:
                print("Audit Risk failure logging error:", logging_error)

        raise HTTPException(
            status_code=400,
            detail="Audit Risk processing failed."
        )