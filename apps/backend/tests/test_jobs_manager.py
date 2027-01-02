"""PDC-7 T5a: uji langsung kontrak manager dengan database sementara dari conftest."""

import pytest

from app.jobs import manager


def test_job_lifecycle_and_result_round_trip():
    job_id = manager.create_job("package_import")
    job = manager.get_job(job_id)
    assert job["type"] == "package_import"
    assert job["status"] == "queued"
    assert job["progress"] == 0
    assert job["result"] is None
    assert job["error"] is None

    manager.update_progress(job_id, 45)
    job = manager.get_job(job_id)
    assert job["status"] == "running"
    assert job["progress"] == 45

    result = {"files": [{"name": "foto café.jpg", "ok": True}], "skipped": []}
    manager.mark_completed(job_id, result)
    job = manager.get_job(job_id)
    assert job["status"] == "completed"
    assert job["progress"] == 100
    assert job["result"] == result
    assert job["error"] is None


def test_failed_job_error_round_trip():
    job_id = manager.create_job("package_import")
    manager.update_progress(job_id, 30)
    error = {"code": "INVALID_FILE", "details": {"files": ["rusak.jpg"]}}
    manager.mark_failed(job_id, error)
    job = manager.get_job(job_id)
    assert job["status"] == "failed"
    assert job["error"] == error
    assert job["result"] is None


def test_repeated_cancel_requests_leave_job_running_until_worker_stops():
    job_id = manager.create_job("package_import")
    manager.update_progress(job_id, 20)
    assert manager.is_cancel_requested(job_id) is False

    manager.request_cancel(job_id)
    job = manager.get_job(job_id)
    assert job["cancel_requested"] is True
    assert manager.is_cancel_requested(job_id) is True
    assert job["status"] == "running"
    manager.request_cancel(job_id)
    assert manager.get_job(job_id) == job

    manager.mark_cancelled(job_id)
    assert manager.get_job(job_id)["status"] == "cancelled"


@pytest.mark.parametrize("status", ["completed", "failed", "cancelled"])
def test_cancel_request_leaves_terminal_job_unchanged(status):
    job_id = manager.create_job("package_import")
    manager.update_progress(job_id, 50)
    if status == "completed":
        manager.mark_completed(job_id, {"count": 3})
    elif status == "failed":
        manager.mark_failed(job_id, {"code": "INVALID_FILE"})
    else:
        manager.mark_cancelled(job_id)

    before = manager.get_job(job_id)
    assert before["status"] == status
    manager.request_cancel(job_id)
    assert manager.get_job(job_id) == before


@pytest.mark.parametrize("operation", [manager.get_job, manager.request_cancel])
def test_unknown_job_raises_key_error(operation):
    missing_id = "00000000-0000-0000-0000-000000000000"
    with pytest.raises(KeyError) as exc:
        operation(missing_id)
    assert exc.value.args == (missing_id,)
