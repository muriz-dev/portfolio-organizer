"""PDC-7: DDL tabel jobs. Diinisialisasi sendiri oleh modul ini (tidak lewat schema PDC-1)."""
import sqlite3

from app.db import get_connection

_JOBS_DDL = """
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued',
    progress INTEGER NOT NULL DEFAULT 0,
    result TEXT,
    error TEXT,
    cancel_requested INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
)
"""


def init_jobs_table(conn: sqlite3.Connection | None = None) -> None:
    """Pastikan tabel jobs ada. Kalau conn tidak diberikan, buka-tutup koneksi sendiri."""
    own = conn is None
    if own:
        conn = get_connection()
    try:
        conn.execute(_JOBS_DDL)
        conn.commit()
    finally:
        if own:
            conn.close()
