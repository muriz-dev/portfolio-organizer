import time
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.jobs import manager


@pytest.fixture()
def isolated_env(tmp_path, monkeypatch):
    """Isolasi PORTFOLIO_DATA_DIR agar test tidak menyentuh library.db asli."""
    data_dir = tmp_path / "portfolio_data"
    data_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("PORTFOLIO_DATA_DIR", str(data_dir))

    try:
        from app import db
        if hasattr(db, "DATA_DIR"):
            monkeypatch.setattr(db, "DATA_DIR", data_dir)
        if hasattr(db, "DB_PATH"):
            monkeypatch.setattr(db, "DB_PATH", data_dir / "library.db")
        if hasattr(db, "init_db"):
            db.init_db()
    except ImportError:
        pass

    return data_dir


@pytest.fixture()
def client(isolated_env):
    return TestClient(app)


# --- GET /jobs/{job_id} ---

def test_get_job_not_found(client):
    """D-005: job_id tidak ada harus 404 dengan format error JSON standar."""
    resp = client.get("/jobs/id-tidak-ada")
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == "JOB_NOT_FOUND"
    assert "message" in body
    assert "details" in body


def test_get_job_success_and_bool_flag(client):
    """GET job aktif mengembalikan field sesuai kontrak & cancel_requested bertipe bool (D-007)."""
    job_id = manager.create_job("test_ingest")
    resp = client.get(f"/jobs/{job_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == job_id
    assert data["type"] == "test_ingest"
    assert data["status"] == "queued"
    assert data["progress"] == 0
    assert data["cancel_requested"] is False


# --- POST /jobs/{job_id}/cancel ---

def test_cancel_job_not_found(client):
    """D-005: cancel job yang tidak ada harus 404 JOB_NOT_FOUND."""
    resp = client.post("/jobs/id-tidak-ada/cancel")
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == "JOB_NOT_FOUND"


def test_cancel_active_job_sets_flag_only(client):
    """D-006/D-008: cancel job aktif hanya set flag, TIDAK langsung mengubah status ke cancelled."""
    job_id = manager.create_job("test_export")
    manager.update_progress(job_id, 25)

    resp = client.post(f"/jobs/{job_id}/cancel")
    assert resp.status_code == 200
    assert resp.json() == {"status": "cancel_requested"}

    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["status"] == "running"
    assert detail["cancel_requested"] is True

    resp2 = client.post(f"/jobs/{job_id}/cancel")
    assert resp2.status_code == 200
    assert resp2.json() == {"status": "cancel_requested"}


@pytest.mark.parametrize("terminal_action,expected_status", [
    (lambda jid: manager.mark_completed(jid, {"ok": True}), "completed"),
    (lambda jid: manager.mark_failed(jid, {"code": "ERR", "message": "boom", "details": {}}), "failed"),
    (lambda jid: manager.mark_cancelled(jid), "cancelled"),
])
def test_cancel_terminal_job_returns_already_finished(client, terminal_action, expected_status):
    """D-008: cancel pada job terminal (completed/failed/cancelled) balas job_already_finished."""
    job_id = manager.create_job("test_terminal")
    if expected_status == "cancelled":
        manager.request_cancel(job_id)
    terminal_action(job_id)

    resp = client.post(f"/jobs/{job_id}/cancel")
    assert resp.status_code == 200
    assert resp.json() == {
        "status": "job_already_finished",
        "job_status": expected_status,
    }


# --- Skenario Partial Failure & Cleanup ---

def test_cancel_cooperative_cleanup_scenario(client, isolated_env):
    """Simulasi worker mengecek cancel flag, membersihkan file temp, lalu mark_cancelled."""
    job_id = manager.create_job("test_worker_cleanup")
    temp_file = isolated_env / f"{job_id}.tmp"
    temp_file.write_text("partial data")

    # User meminta cancel lewat API
    resp = client.post(f"/jobs/{job_id}/cancel")
    assert resp.status_code == 200
    assert resp.json() == {"status": "cancel_requested"}

    # Worker mendeteksi cancel flag, cleanup file temp, lalu mark_cancelled
    assert manager.is_cancel_requested(job_id) is True
    if temp_file.exists():
        temp_file.unlink()
    manager.mark_cancelled(job_id)

    assert not temp_file.exists()
    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["status"] == "cancelled"
    assert detail["cancel_requested"] is True

def test_partial_failure_stays_completed_with_errors_in_result(client):
    """D-007 & M3: partial failure tetap status 'completed' dengan error per-item di dalam result."""
    job_id = manager.create_job("media_import")
    manager.update_progress(job_id, 50)
    result_payload = {
        "imported": 3,
        "errors": [
            {"item": "a.jpg", "code": "INVALID_FORMAT", "message": "format tidak didukung"},
            {"item": "b.jpg", "code": "READ_ERROR", "message": "file korup"},
        ],
    }
    manager.mark_completed(job_id, result_payload)

    detail = client.get(f"/jobs/{job_id}").json()
    assert detail["status"] == "completed"
    assert detail["progress"] == 100
    assert detail["error"] is None
    assert detail["result"] == result_payload


# --- Benchmark singkat untuk timing_report.md ---

def test_endpoint_timing_smoke(client):
    """Cek waktu respons dasar GET & POST /cancel tetap cepat."""
    job_id = manager.create_job("test_timing")

    t0 = time.perf_counter()
    assert client.get(f"/jobs/{job_id}").status_code == 200
    get_ms = (time.perf_counter() - t0) * 1000

    t1 = time.perf_counter()
    assert client.post(f"/jobs/{job_id}/cancel").status_code == 200
    cancel_ms = (time.perf_counter() - t1) * 1000

    assert get_ms < 500
    assert cancel_ms < 500