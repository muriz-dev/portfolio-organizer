from fastapi import APIRouter
from fastapi.responses import JSONResponse
from app.jobs.manager import get_job, request_cancel, mark_cancelled

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.get("/{job_id}")
def get_job_endpoint(job_id: str):
    try:
        return get_job(job_id)
    except KeyError:
        return JSONResponse(
            status_code=404,
            content={
                "code": "JOB_NOT_FOUND",
                "message": "Job tidak ditemukan",
                "details": {"job_id": job_id},
            },
        )

@router.post("/{job_id}/cancel")
def cancel_job_endpoint(job_id: str):
    try:
        request_cancel(job_id) # update cancel_requested to 1 (1 means request) or not (still 0 or 1)
        job = get_job(job_id)
    except KeyError:
        return JSONResponse(
            status_code=404,
            content={
                "code": "JOB_NOT_FOUND",
                "message": "Job tidak ditemukan",
                "details": {"job_id": job_id},
            },
        )

    if job["status"] == "completed" or job["status"] == "failed" or job["status"] == "cancelled":
        return {
            "status": "job_already_finished",
            "job_status": job["status"],
        }
    else:
        message = {"status": "cancel_requested"}
        mark_cancelled(job_id) # status: cancelled (dalam db)
        return message