# Kontrak Publik PDC-7 — Job & Progress Infrastruktur

**Status: DISEPAKATI TIM** (implementasi core T2–T4 + helper D-014 selesai; test T5
menyusul). Kontrak resmi tetap Issue #13 + `SPEC.md` §6. Ringkasan keputusan:
`decisions.md` D-003–D-010, D-014.

## 1. Tujuan

PDC-7 menyediakan job async generik untuk pekerjaan panjang: menyimpan status, progress,
result/error, dan mendukung pembatalan kooperatif. Detail penyimpanan (SQL) tersembunyi di
`app/jobs/manager.py`. Tabel `jobs` diinisialisasi sendiri oleh modul `app/jobs/`
(`CREATE TABLE IF NOT EXISTS`) — tidak mengubah `app/models/schema.sql` milik PDC-1 (D-003).

## 2. API Python (manager.py)

Modul pemakai cukup import dari `app.jobs.manager`:

| Fungsi | Return | Perilaku |
|---|---|---|
| `create_job(job_type: str) -> str` | `job_id` (UUID) | Insert job baru berstatus `queued` |
| `update_progress(job_id, percent, message=None)` | `None` | Set status `running`, simpan progress 0–100; parameter `message` diterima tetapi diabaikan (D-004) |
| `mark_completed(job_id, result: dict)` | `None` | Status `completed`, progress 100, simpan result |
| `mark_failed(job_id, error: dict)` | `None` | Status `failed`, simpan error `{code, message, details}` |
| `mark_cancelled(job_id)` | `None` | Status `cancelled` |
| `get_job(job_id)` | `dict` | Ambil job; `result`/`error` sudah di-parse dari JSON; `KeyError` kalau tidak ada |
| `request_cancel(job_id)` | `None` | Set flag `cancel_requested = 1` untuk job aktif; `KeyError` kalau job tidak ada; job terminal tidak diubah (D-008) |
| `is_cancel_requested(job_id)` | `bool` | Dipanggil berkala oleh worker |
| `export_job(job_id)` | `dict` | D-014: snapshot raw row job (semua kolom, termasuk `cancel_requested`) sebelum swap `library.db`; `KeyError` kalau tidak ada. Opaque — hanya diteruskan ke `restore_job` |
| `restore_job(snapshot)` | `None` | D-014: tulis balik snapshot ke `library.db` baru (`INSERT OR REPLACE` + `init_jobs_table()`); panggil segera setelah swap, sebelum `mark_*` |

> Catatan: modul pemakai tidak boleh menulis SQL ke tabel `jobs` langsung.

### Konvensi `job_type` (D-009)

| Modul pemakai | `job_type` |
|---|---|
| PDC-2 | `media_import` |
| PDC-6 | `pdf_export` |
| PDC-8 | `package_export` |
| PDC-9 | `package_import` |

Lowercase snake_case, disimpan apa adanya tanpa validasi daftar tertutup. Tipe baru diumumkan
di Issue #13 dan dicatat di sini.

## 3. State machine

`queued → running → completed | failed | cancelled`

- Job `running` harus bisa di-cancel secara kooperatif (worker mengecek
  `is_cancel_requested()` berkala, berhenti, cleanup, lalu `mark_cancelled`).
- Sebagian item gagal **tidak** menggagalkan seluruh job: status tetap `completed`, daftar
  error per-item ada di `result`.

## 4. HTTP API

| Method & Path | Response sukses | Id tidak ada |
|---|---|---|
| `GET /jobs/{job_id}` | 200 objek job (lihat contoh) | 404 `JOB_NOT_FOUND` |
| `POST /jobs/{job_id}/cancel` | Job aktif: 200 `{"status": "cancel_requested"}`; job terminal: 200 `{"status": "job_already_finished", "job_status": "<status>"}` | 404 `JOB_NOT_FOUND` |

Contoh `GET /jobs/{job_id}` (D-007):

```json
{
  "id": "3f2c...",
  "type": "media_import",
  "status": "running",
  "progress": 42,
  "result": null,
  "error": null,
  "cancel_requested": false,
  "created_at": "2026-12-22 10:00:00"
}
```

- `progress`: integer 0–100.
- `result`: `null` kecuali status `completed`; objek bebas milik modul pemanggil (opaque bagi
  PDC-7). Partial failure: status tetap `completed`, daftar error per-item di dalam `result`
  (mis. `result.errors`).
- `error`: `null` kecuali status `failed`; format `{"code", "message", "details"}`.
- `cancel_requested`: boolean.
- `message` dari `update_progress` tidak dikembalikan (D-004).

Format error standar (SPEC §6):

```json
{ "code": "JOB_NOT_FOUND", "message": "Job tidak ditemukan", "details": {"job_id": "..."} }
```

## 5. Kontrak cancel & cleanup (D-006, D-008)

- Worker modul pemakai wajib mengecek `is_cancel_requested(job_id)` di dalam loop-nya secara
  berkala.
- Saat cancel diminta: worker berhenti, membersihkan sendiri file sementara yang sudah
  dibuatnya (mis. blok `finally`/cleanup milik worker), lalu memanggil
  `mark_cancelled(job_id)`. PDC-7 tidak melacak path temp.
- Cancel berulang pada job aktif idempoten: flag tetap 1, response
  `{"status": "cancel_requested"}`.
- Cancel pada job terminal tidak mengubah state/flag; response
  `{"status": "job_already_finished", "job_status": "<status>"}`.

### Swap `library.db` (D-014)

Khusus PDC-9 (`package_import`) yang menukar `library.db` saat job masih berjalan:

1. Sebelum swap: `snapshot = export_job(job_id)` (setelah cek `is_cancel_requested()`).
2. Tutup koneksi SQLite + `PRAGMA wal_checkpoint(TRUNCATE)` (tangani `-wal`/`-shm`), lalu swap.
3. Segera setelah swap sukses: `restore_job(snapshot)` — sebelum
   `mark_completed`/`mark_failed`/`mark_cancelled`.
4. Tidak ada fallback in-memory di router; kalau swap gagal, rollback ke DB lama.

## 6. Cara pakai oleh modul pemakai (ringkas)

1. `job_id = create_job("<tipe>")`.
2. Jalankan pekerjaan di background/thread/process terpisah (request utama langsung balas
   `202 {"job_id": ...}`).
3. Di dalam loop: cek `is_cancel_requested(job_id)`, panggil `update_progress(...)` berkala.
4. Selesai: `mark_completed(job_id, result)` (termasuk daftar error per-item bila ada).
5. Gagal total: `mark_failed(job_id, {"code": ..., "message": ..., "details": ...})`.
6. Dibatalkan: cleanup file sementara lalu `mark_cancelled(job_id)`.

## 7. Registrasi router (D-010)

`app/jobs/router.py` → `router = APIRouter(prefix="/jobs", tags=["jobs"])`; di `app/main.py`:

```python
from app.jobs.router import router as jobs_router
app.include_router(jobs_router)
```

Dikerjakan di sub-branch pemilik T4 (Arsya), diumumkan di Issue #13, tanpa mengubah router
modul lain.

## 8. Teknik PDC wajib §8 yang relevan (D-002)

Dosen mengonfirmasi 4 teknik PDC §8 berlaku untuk semua kelompok, tetapi tiap kelompok cukup
menerapkan teknik yang relevan. PDC-7 menerapkan:

- **Single machine, bukan distributed** — app offline tanpa server hosted; PDC-7 hanya
  infrastruktur state job lokal, tidak ada mesin lain untuk dikoordinasi.
- **Single-writer + WAL mode di SQLite** — `app/db.py` menjalankan
  `PRAGMA journal_mode=WAL`; semua operasi tulis `app/jobs/manager.py` buka-tutup koneksi per
  operasi, tidak menyimpan state di memori.

Tidak diterapkan di PDC-7:

- **Process pool / data parallelism** — tidak ada kerja CPU-heavy (hashing, thumbnail, render)
  di modul ini; worker job berjalan di process/thread milik modul pemanggil (PDC-2/PDC-3).
- **FTS5 indexing** — tidak ada fitur pencarian di PDC-7; pencarian/indexing milik PDC-4.

## 9. Proses perubahan kontrak

Kontrak ini disimpan di `docs/team/` untuk koordinasi internal dan modul pemakai. Perubahan
yang memengaruhi pemakai diumumkan lewat komentar di Issue #13 dan Issue modul terkait.
