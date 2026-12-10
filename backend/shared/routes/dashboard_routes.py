from fastapi import APIRouter, Depends, HTTPException

from shared.authentication import get_current_user_context


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


MODULE_NAMES = {
    "bank_reconciliation": "Bank Reconciliation",
    "invoice_processing": "Invoice Processing",
    "gst_return": "GST Return",
    "tds_reconciliation": "TDS Reconciliation",
    "payroll": "Payroll Processing",
    "financial_statements": "Financial Statements",
}


@router.get("/stats")
def get_dashboard_stats(
    context: dict = Depends(get_current_user_context)
):
    """
    Return dashboard statistics and recent activity
    for the authenticated user.
    """

    try:
        supabase = context["supabase"]

        # -----------------------------------------
        # 1. FETCH CLIENTS
        # -----------------------------------------

        clients_response = (
            supabase
            .table("clients")
            .select("id")
            .execute()
        )

        total_clients = len(clients_response.data or [])

        # -----------------------------------------
        # 2. FETCH PROCESSING JOBS
        # -----------------------------------------

        jobs_response = (
            supabase
            .table("processing_jobs")
            .select(
                "id, job_name, module_type, status, created_at"
            )
            .order("created_at", desc=True)
            .execute()
        )

        jobs = jobs_response.data or []

        total_jobs = len(jobs)

        completed_jobs = 0
        processing_jobs = 0
        failed_jobs = 0

        for job in jobs:

            status = str(
                job.get("status", "")
            ).lower()

            if status == "completed":
                completed_jobs += 1

            elif status == "failed":
                failed_jobs += 1

            elif status in ("processing", "pending"):
                processing_jobs += 1

        # -----------------------------------------
        # 3. FETCH UNRESOLVED EXCEPTIONS
        # -----------------------------------------

        exceptions_response = (
            supabase
            .table("exceptions")
            .select("job_id, is_resolved")
            .eq("is_resolved", False)
            .execute()
        )

        exceptions = exceptions_response.data or []

        # Count distinct jobs having unresolved exceptions.
        review_job_ids = {
            str(exception["job_id"])
            for exception in exceptions
            if exception.get("job_id")
        }

        review_jobs = len(review_job_ids)

        # -----------------------------------------
        # 4. PREPARE RECENT ACTIVITY
        # -----------------------------------------

        recent_activity = []

        for job in jobs[:10]:

            module_type = job.get("module_type", "")

            task_name = MODULE_NAMES.get(
                module_type,
                job.get("job_name", "Processing Task")
            )

            job_id = str(job.get("id", ""))

            recent_activity.append({
                "id": job_id,
                "client": "Unassigned",
                "task": task_name,
                "date": job.get("created_at"),
                "status": job.get("status", "unknown")
            })

        # -----------------------------------------
        # 5. RETURN DASHBOARD DATA
        # -----------------------------------------

        return {
            "success": True,

            "clients": total_clients,

            "jobs": total_jobs,

            "completed": completed_jobs,

            "processing": processing_jobs,

            "failed": failed_jobs,

            "review": review_jobs,

            "agents": 6,

            "copilots": 6,

            "recent_activity": recent_activity
        }

    except Exception as error:

        print(
            "Dashboard statistics error:",
            str(error)
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve dashboard statistics."
        )