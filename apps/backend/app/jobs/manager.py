"""PDC-7: job manager generik dipakai modul lain. Lihat README.md untuk kode lengkapnya."""

import json
import uuid
from app.db import get_connection
from app.jobs.schema import init_jobs_table

_TERMINAL_STATUSES = ("completed", "failed", "cancelled")

def _get_conn():
    conn = get_connection()
    init_jobs_table(conn)
    return conn

def create_job(job_type: str) -> str:
    job_id = str(uuid.uuid4())
    conn = _get_conn()
    try:
        conn.execute("INSERT INTO jobs (id, type) VALUES (?, ?)", (job_id, job_type))
        conn.commit()
    finally:
        conn.close()
    return job_id


def update_progress(job_id: str, percent: int, message: str | None = None) -> None:
    conn = _get_conn()
    try:
        conn.execute(
            "UPDATE jobs SET status = 'running', progress = ? WHERE id = ?",
            (percent, job_id),
        )
        conn.commit()
    finally:
        conn.close()


def mark_completed(job_id: str, result: dict) -> None:
    conn = _get_conn()
    try:
        conn.execute(
            "UPDATE jobs SET status = 'completed', progress = 100, result = ? WHERE id = ?",
            (json.dumps(result), job_id),
        )
        conn.commit()
    finally:
        conn.close()


def mark_failed(job_id: str, error: dict) -> None:
    conn = _get_conn()
    try:
        conn.execute(
            "UPDATE jobs SET status = 'failed', error = ? WHERE id = ?",
            (json.dumps(error), job_id),
        )
        conn.commit()
    finally:
        conn.close()


def mark_cancelled(job_id: str) -> None:
    conn = _get_conn()
    try:
        conn.execute(
            "UPDATE jobs SET status = 'cancelled' WHERE id = ?",
            (job_id,),
        )
        conn.commit()
    finally:
        conn.close()


def get_job(job_id: str) -> dict:
    conn = _get_conn()
    try:
        row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
    finally:
        conn.close()

    if not row:
        raise KeyError(job_id)  # mapping ke 404 di router.py

    data = dict(row)
    if data["result"]:
        data["result"] = json.loads(data["result"])
    if data["error"]:
        data["error"] = json.loads(data["error"])
    data["cancel_requested"] = bool(data["cancel_requested"])  # D-007
    return data


def request_cancel(job_id: str) -> None:
    conn = _get_conn()
    try:
        row = conn.execute("SELECT status FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if not row:
            raise KeyError(job_id)  # D-005
        if row[0] in _TERMINAL_STATUSES:
            return  # D-008: job terminal tidak diubah
        conn.execute("UPDATE jobs SET cancel_requested = 1 WHERE id = ?", (job_id,))
        conn.commit()
    finally:
        conn.close()

def is_cancel_requested(job_id: str) -> bool:
    conn = _get_conn()
    try:
        row = conn.execute(
            "SELECT cancel_requested FROM jobs WHERE id = ?", (job_id,)
        ).fetchone()
    finally:
        conn.close()
    return bool(row and row[0])
