from fastapi import APIRouter, HTTPException
from manager import get_job, request_cancel

router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.get("/jobs/{job_id}")
def get_job_endpoint(job_id: str):
    try:
        return get_job(job_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Job tidak ditemukan")

@router.post("/jobs/{job_id}/cancel")
def cancel_job_endpoint(job_id: str):
    request_cancel(job_id)
    return {"status": "cancel_requested"}