"""Test D-014: export_job/restore_job menjaga row job melewati swap library.db (PDC-9)."""

import pytest

from app.db import get_connection
from app.jobs.manager import (
    create_job,
    export_job,
    get_job,
    mark_completed,
    request_cancel,
    restore_job,
    update_progress,
)


def test_export_job_unknown_id_raises_key_error():
    with pytest.raises(KeyError):
        export_job("00000000-0000-0000-0000-000000000000")


def test_export_and_restore_job_round_trip():
    job_id = create_job("package_import")
    update_progress(job_id, 60)
    request_cancel(job_id)
    before = get_job(job_id)

    snapshot = export_job(job_id)
    assert snapshot["id"] == job_id
    assert snapshot["cancel_requested"] == 1

    conn = get_connection()
    try:
        conn.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
        conn.commit()
    finally:
        conn.close()
    with pytest.raises(KeyError):
        get_job(job_id)

    restore_job(snapshot)
    assert get_job(job_id) == before

    mark_completed(job_id, {"ok": True})
    final = get_job(job_id)
    assert final["status"] == "completed"
    assert final["result"] == {"ok": True}


def test_restore_job_recreates_missing_table():
    job_id = create_job("pdf_export")
    snapshot = export_job(job_id)

    conn = get_connection()
    try:
        conn.execute("DROP TABLE jobs")
        conn.commit()
    finally:
        conn.close()

    restore_job(snapshot)
    assert get_job(job_id)["id"] == job_id
