from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends
)

from shared.authentication import get_current_user_context

from ..persistence import (
    create_copilot_job,
    save_copilot_upload,
    save_copilot_extracted_data,
    save_copilot_result,
    save_copilot_exceptions,
    complete_copilot_job,
    fail_copilot_job
)

from .extraction import extract_ledger
from .validation import validate_ledger
from .analysis import summarize_ledger
from .anomaly_detection import detect_ledger_anomalies


router = APIRouter(
    prefix="/ledger-analysis",
    tags=["CA Co-Pilot: Ledger Analysis"]
)


MODULE_NAME = "ledger_analysis"
MODULE_TYPE = "copilot_ledger_analysis"


@router.post("/analyze")
async def analyze_ledger(
    file: UploadFile = File(...),
    context: dict = Depends(get_current_user_context)
):
    supabase = context["supabase"]
    user_id = context["user"]["id"]
    access_token = context["access_token"]

    job_id = None

    try:

        # -------------------------------------
        # 1. CREATE PROCESSING JOB
        # -------------------------------------

        job_id = create_copilot_job(
            supabase,
            user_id,
            "Ledger Analysis",
            MODULE_TYPE
        )

        # -------------------------------------
        # 2. UPLOAD ORIGINAL FILE
        # -------------------------------------

        document = save_copilot_upload(
            supabase,
            user_id,
            access_token,
            job_id,
            file,
            MODULE_NAME
        )

        # -------------------------------------
        # 3. EXTRACT LEDGER
        # -------------------------------------

        file.file.seek(0)

        df = extract_ledger(file)

        # -------------------------------------
        # 4. VALIDATE LEDGER
        # -------------------------------------

        validation = validate_ledger(df)

        if not validation["valid"]:
            raise HTTPException(
                status_code=422,
                detail=validation["errors"]
            )

        # -------------------------------------
        # 5. SAVE EXTRACTED DATA
        # -------------------------------------

        extracted_records = (
            df.astype(object)
            .where(df.notna(), None)
            .to_dict(orient="records")
        )

        save_copilot_extracted_data(
            supabase,
            job_id,
            document["document_id"],
            MODULE_TYPE,
            extracted_records
        )

        # -------------------------------------
        # 6. RUN EXISTING ANALYSIS
        # -------------------------------------

        summary = summarize_ledger(df)

        anomalies = detect_ledger_anomalies(df)

        result = {
            "validation": validation,
            "summary": summary,
            "anomalies": anomalies
        }

        # -------------------------------------
        # 7. SAVE PROCESSING RESULT
        # -------------------------------------

        save_copilot_result(
            supabase,
            job_id,
            MODULE_TYPE,
            result
        )

        # -------------------------------------
        # 8. SAVE DETECTED EXCEPTIONS
        # -------------------------------------

        detected_exceptions = []

        for entry in anomalies.get("high_value_entries", []):

            detected_exceptions.append({
                "exception_type": "high_value_ledger_entry",
                "description": (
                    "High-value ledger entry detected: "
                    + str(entry)
                ),
                "severity": "medium"
            })

        for entry in anomalies.get("possible_duplicates", []):

            detected_exceptions.append({
                "exception_type": "possible_duplicate_ledger_entry",
                "description": (
                    "Possible duplicate ledger entry detected: "
                    + str(entry)
                ),
                "severity": "high"
            })

        if detected_exceptions:
            save_copilot_exceptions(
                supabase,
                job_id,
                detected_exceptions
            )

        # -------------------------------------
        # 9. COMPLETE JOB AND AUDIT LOG
        # -------------------------------------

        complete_copilot_job(
            supabase,
            job_id,
            user_id,
            MODULE_NAME,
            {
                "document_id": document["document_id"],
                "total_rows": summary["total_rows"],
                "exception_count": len(detected_exceptions)
            }
        )

        # -------------------------------------
        # 10. RETURN EXISTING API RESPONSE
        # -------------------------------------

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
                print("Ledger failure logging error:", logging_error)

        raise

    except Exception as exc:

        print("Ledger Analysis error:", str(exc))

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
                print("Ledger failure logging error:", logging_error)

        raise HTTPException(
            status_code=400,
            detail="Ledger Analysis processing failed."
        )