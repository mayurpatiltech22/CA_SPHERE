import json
import tempfile

from datetime import datetime, timezone
from pathlib import Path

from shared.storage import upload_file


def json_safe(value):
    """Convert analysis output into JSON-compatible Python values."""

    if isinstance(value, dict):
        return {
            str(key): json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]

    if hasattr(value, "item"):
        try:
            return json_safe(value.item())
        except (ValueError, TypeError):
            pass

    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            return None

    if isinstance(value, datetime):
        return value.isoformat()

    if hasattr(value, "isoformat") and not isinstance(value, str):
        try:
            return value.isoformat()
        except (ValueError, TypeError):
            pass

    if value is None or isinstance(value, (str, int, float, bool)):
        return value

    return str(value)


def create_copilot_job(
    supabase,
    user_id,
    module_name,
    module_type
):
    """Create a processing job for a CA Co-Pilot."""

    response = (
        supabase
        .table("processing_jobs")
        .insert({
            "job_name": f"{module_name} Processing",
            "module_type": module_type,
            "status": "processing",
            "created_by": user_id,
            "started_at": datetime.now(timezone.utc).isoformat()
        })
        .execute()
    )

    if not response.data:
        raise RuntimeError("Unable to create Co-Pilot processing job.")

    return response.data[0]["id"]


def save_copilot_upload(
    supabase,
    user_id,
    access_token,
    job_id,
    upload,
    module_slug
):
    """Upload an original Co-Pilot file and save its metadata."""

    original_name = Path(upload.filename or "upload.csv").name
    suffix = Path(original_name).suffix.lower()

    if suffix not in {".csv", ".xlsx", ".xls", ".pdf", ".txt"}:
        raise ValueError("Unsupported uploaded file format.")

    upload.file.seek(0)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=suffix,
            delete=False
        ) as temporary_file:

            temp_path = temporary_file.name

            while True:
                chunk = upload.file.read(1024 * 1024)

                if not chunk:
                    break

                temporary_file.write(chunk)

        upload.file.seek(0)

        file_size = Path(temp_path).stat().st_size

        if file_size == 0:
            raise ValueError("Uploaded file is empty.")

        destination = (
            f"copilot/{module_slug}/{job_id}/{original_name}"
        )

        storage_response = upload_file(
            file_path=temp_path,
            user_id=user_id,
            access_token=access_token,
            destination_path=destination
        )

        document_response = (
            supabase
            .table("uploaded_documents")
            .insert({
                "job_id": job_id,
                "file_name": original_name,
                "file_type": suffix.lstrip("."),
                "storage_path": storage_response["storage_path"],
                "file_size": file_size,
                "uploaded_by": user_id
            })
            .execute()
        )

        if not document_response.data:
            raise RuntimeError(
                "Unable to save uploaded document metadata."
            )

        return {
            "document_id": document_response.data[0]["id"],
            "file_name": original_name,
            "storage_path": storage_response["storage_path"],
            "file_size": file_size
        }

    finally:
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)

        upload.file.seek(0)


def save_copilot_extracted_data(
    supabase,
    job_id,
    document_id,
    module_type,
    extracted_content
):
    """Save extracted information associated with an uploaded document."""
def save_copilot_json_input(
    supabase,
    job_id,
    module_type,
    input_data
):
    """Save JSON request data for a Co-Pilot processing job."""

    response = (
        supabase
        .table("extracted_data")
        .insert({
            "job_id": job_id,
            "document_id": None,
            "extraction_type": module_type,
            "extracted_content": json_safe(input_data)
        })
        .execute()
    )

    return response.data
    safe_content = json_safe(extracted_content)

    response = (
        supabase
        .table("extracted_data")
        .insert({
            "job_id": job_id,
            "document_id": document_id,
            "extraction_type": module_type,
            "extracted_content": safe_content
        })
        .execute()
    )

    return response.data


def save_copilot_result(
    supabase,
    job_id,
    module_type,
    result
):
    """Save the final Co-Pilot analysis result."""

    safe_result = json_safe(result)

    response = (
        supabase
        .table("processing_results")
        .insert({
            "job_id": job_id,
            "module_type": module_type,
            "feature_name": "copilot_analysis",
            "result_data": safe_result,
            "status": "completed"
        })
        .execute()
    )

    return response.data


def save_copilot_exceptions(
    supabase,
    job_id,
    exceptions
):
    """Save identified analysis exceptions."""

    saved = []

    for exception in exceptions:

        response = (
            supabase
            .table("exceptions")
            .insert({
                "job_id": job_id,
                "exception_type": exception["exception_type"],
                "description": exception["description"],
                "severity": exception.get("severity", "medium"),
                "is_resolved": False
            })
            .execute()
        )

        saved.extend(response.data or [])

    return saved


def complete_copilot_job(
    supabase,
    job_id,
    user_id,
    module_name,
    details=None
):
    """Mark a Co-Pilot job completed and record audit activity."""

    now = datetime.now(timezone.utc).isoformat()

    supabase.table("processing_jobs").update({
        "status": "completed",
        "completed_at": now
    }).eq("id", job_id).execute()

    supabase.table("audit_logs").insert({
        "user_id": user_id,
        "action": f"{module_name}_completed",
        "entity_type": "processing_jobs",
        "entity_id": job_id,
        "details": json_safe(details or {})
    }).execute()


def fail_copilot_job(
    supabase,
    job_id,
    user_id,
    module_name,
    error
):
    """Mark a failed Co-Pilot job and record the failure."""

    now = datetime.now(timezone.utc).isoformat()

    supabase.table("processing_jobs").update({
        "status": "failed",
        "completed_at": now
    }).eq("id", job_id).execute()

    supabase.table("audit_logs").insert({
        "user_id": user_id,
        "action": f"{module_name}_failed",
        "entity_type": "processing_jobs",
        "entity_id": job_id,
        "details": {
            "error": str(error)[:1000]
        }
    }).execute()