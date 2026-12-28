"""
Entry point FastAPI. Menggabungkan semua router modul. JANGAN taruh logic bisnis di sini --
logic masing-masing modul ada di foldernya sendiri (app/routers, app/ingest, dst).

Jalankan dengan: uvicorn app.main:app --reload
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.routers import activities, portfolios
from app.jobs.router import router as jobs_router

app = FastAPI(title="Portfolio Organizer — Backend", version="0.1.0")

app.include_router(activities.router)
app.include_router(portfolios.router)
app.include_router(jobs_router)
# TODO (modul lain): daftarkan router modulmu di sini kalau bikin router baru,
# contoh: dari app.search import router sebagai search_router, lalu app.include_router(search_router)


@app.exception_handler(NotImplementedError)
def not_implemented_handler(request: Request, exc: NotImplementedError):
    """Supaya endpoint yang masih TODO balas 501 JSON rapi (format SPEC.md §6), bukan crash
    500 polos. Frontend/BFF sudah menangani status 501 ini dengan baik -- lihat
    apps/frontend/src/shared/api.js. Jangan hapus handler ini."""
    return JSONResponse(
        status_code=501,
        content={
            "code": "NOT_IMPLEMENTED",
            "message": str(exc) or "Endpoint ini belum diimplementasikan.",
            "details": {"path": str(request.url.path)},
        },
    )


@app.get("/health")
def health():
    """Dipakai BFF untuk cek backend masih hidup (lihat SPEC.md §6 soal backend mati total)."""
    return {"status": "ok"}
