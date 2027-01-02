"""PDC-8 — endpoint POST /transfer/export."""
import threading
import time
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

from app import db
from app.jobs import manager
from app.transfer.export_package import (ExportCancelled, PackageTooLarge,
                                         build_package)

router = APIRouter(prefix="/transfer", tags=["transfer"])


class ExportRequest(BaseModel):
    output_path: str | None = None


def _default_output() -> Path:
    stamp = time.strftime("%Y%m%d-%H%M%S")
    return db.DATA_DIR.parent / "exports" / f"portfolio-{stamp}.portfolioorg"


def _run_export(job_id: str, output_path: str) -> None:
    try:
        manager.update_progress(job_id, 0)
        result = build_package(
            str(db.DATA_DIR),
            output_path,
            on_progress=lambda percent: manager.update_progress(job_id, percent),
            should_cancel=lambda: manager.is_cancel_requested(job_id),
        )
        manager.mark_completed(job_id, result)
    except ExportCancelled:
        manager.mark_cancelled(job_id)
    except PackageTooLarge as exc:
        manager.mark_failed(job_id, {"code": "FAT32_LIMIT", "message": str(exc), "details": {}})
    except Exception as exc:  # job tidak boleh menggantung di status running
        manager.mark_failed(job_id, {
            "code": "EXPORT_FAILED",
            "message": "Export package gagal",
            "details": {"reason": str(exc)},
        })


@router.post("/export", status_code=202)
def export_package(request: ExportRequest | None = None):
    output = (request and request.output_path) or str(_default_output())
    job_id = manager.create_job("package_export")
    threading.Thread(target=_run_export, args=(job_id, output), daemon=False).start()
    return {"job_id": job_id}
