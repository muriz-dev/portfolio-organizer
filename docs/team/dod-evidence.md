# Kerangka Bukti DoD — PDC-7 (T7)

Dokumen kerja untuk **T7 — Bukti DoD & koordinasi Issue** (pemilik: Rizki). Isinya daftar
perintah/cara pembuktian tiap poin DoD resmi (lihat [`definition-of-done.md`](./definition-of-done.md)
§1, sumber utama Issue #13), supaya setelah T4–T6 selesai tinggal dijalankan dan output-nya
ditempel ke Issue #13.

**Aturan:** jangan mencentang tanpa output nyata. Semua perintah dijalankan pakai data
sementara (`PORTFOLIO_DATA_DIR`) supaya `data/` asli tidak tercemar.

## Persiapan umum

```bash
cd apps/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# data sementara khusus bukti DoD (dipakai backend DAN shell yang mengisi job)
export PORTFOLIO_DATA_DIR="$(mktemp -d)"
echo "PORTFOLIO_DATA_DIR=$PORTFOLIO_DATA_DIR"

# terminal terpisah untuk backend
uvicorn app.main:app --reload
# base URL: http://127.0.0.1:8000
```

Catatan: `main.py` baru mendaftarkan router jobs setelah **T4** selesai. Perintah curl di
bawah ini baru berlaku setelah itu; sebelum T4, hanya bagian tabel/manager/test yang bisa
dijalankan.

---

## 1. Tabel `jobs` lengkap

**DoD:** tabel `jobs` dengan kolom `id`, `type`, `status`, `progress`, `result`, `error`,
`cancel_requested`, `created_at`.

**Cara bukti:** cetak `PRAGMA table_info(jobs)` dari DB yang dipakai backend (env
`PORTFOLIO_DATA_DIR` sama).

```bash
python - <<'PY'
from app.db import DB_PATH, get_connection
from app.jobs.schema import init_jobs_table

conn = get_connection()
init_jobs_table(conn)
print("DB:", DB_PATH)
for row in conn.execute("PRAGMA table_info(jobs)"):
    print(tuple(row))
conn.close()
PY
```

**Output (diperoleh 2026-12-25, data sementara `PORTFOLIO_DATA_DIR`):**

```
DB: /tmp/tmp.W7n0BP5BOg/library.db
(0, 'id', 'TEXT', 0, None, 1)
(1, 'type', 'TEXT', 1, None, 0)
(2, 'status', 'TEXT', 1, "'queued'", 0)
(3, 'progress', 'INTEGER', 1, '0', 0)
(4, 'result', 'TEXT', 0, None, 0)
(5, 'error', 'TEXT', 0, None, 0)
(6, 'cancel_requested', 'INTEGER', 1, '0', 0)
(7, 'created_at', 'TEXT', 1, "datetime('now')", 0)
```

8 kolom sesuai DoD: `id`, `type`, `status`, `progress`, `result`, `error`,
`cancel_requested`, `created_at`.

---

## 2. Modul lain bisa import manager tanpa tahu SQL

**DoD:** modul lain `from app.jobs.manager import create_job, update_progress, ...` tanpa
perlu tahu detail penyimpanan.

**Cara bukti:** jalankan snippet import + alur singkat (create → update → complete → get);
untuk bukti yang benar-benar "dipakai modul lain", lengkapi dengan log test integrasi T6
(PDC-2 atau PDC-6) — lihat poin 8.

```bash
python - <<'PY'
from app.jobs.manager import create_job, update_progress, mark_completed, get_job

job_id = create_job("media_import")
update_progress(job_id, 50)
mark_completed(job_id, {"ok": True})
print(job_id)
print(get_job(job_id))
PY
```

**Output snippet import (diperoleh 2026-12-25, data sementara `PORTFOLIO_DATA_DIR`):**

```
ef87bb23-2e10-4698-9ab5-1c43ba9134ae
{'id': 'ef87bb23-2e10-4698-9ab5-1c43ba9134ae', 'type': 'media_import', 'status': 'completed', 'progress': 100, 'result': {'ok': True}, 'error': None, 'cancel_requested': False, 'created_at': '2026-12-25 06:52:00'}
```

**Bukti pemakai modul lain (isi nanti):**

```
<TBD: tempel log test integrasi modul pemakai (T6)>
```

---

## 3. `GET /jobs/{id}` mengembalikan status, progress, result/error sesuai state

**DoD:** GET mengembalikan status terkini, progress, dan hasil/error sesuai state.

**Cara bukti:** siapkan 1 job per state lewat `manager.py` (pakai `PORTFOLIO_DATA_DIR` yang
sama dengan uvicorn), lalu curl `/jobs/{id}` untuk tiap id. Bentuk response mengikuti D-007.

```bash
# buat job contoh untuk tiap state; simpan id-nya
python - <<'PY'
import json
from app.jobs.manager import (
    create_job, update_progress, mark_completed, mark_failed, mark_cancelled,
)

ids = {}
ids["queued"] = create_job("media_import")
ids["running"] = create_job("media_import"); update_progress(ids["running"], 42)
ids["completed"] = create_job("pdf_export"); mark_completed(ids["completed"], {"path": "/tmp/x.pdf"})
ids["completed_partial"] = create_job("media_import"); mark_completed(
    ids["completed_partial"],
    {"success": 197, "duplicate": 0, "errors": [{"file": "rusak.jpg", "code": "MEDIA_CORRUPT", "message": "File tidak bisa dibaca"}]},
)
ids["failed"] = create_job("pdf_export"); mark_failed(
    ids["failed"], {"code": "EXPORT_FAILED", "message": "Render gagal", "details": {"portfolio_id": "x"}}
)
ids["cancelled"] = create_job("media_import"); mark_cancelled(ids["cancelled"])
print(json.dumps(ids, indent=2))
PY

# curl per state (ganti <ID> dari output atas)
curl -s http://127.0.0.1:8000/jobs/<ID_QUEUED>
curl -s http://127.0.0.1:8000/jobs/<ID_RUNNING>
curl -s http://127.0.0.1:8000/jobs/<ID_COMPLETED>
curl -s http://127.0.0.1:8000/jobs/<ID_COMPLETED_PARTIAL>
curl -s http://127.0.0.1:8000/jobs/<ID_FAILED>
curl -s http://127.0.0.1:8000/jobs/<ID_CANCELLED>
```

Yang dicek: `queued` → progress 0, result/error null; `running` → progress 42; `completed` →
progress 100 + `result`; `failed` → `error` `{code, message, details}`; `cancelled` → status
`cancelled`; `cancel_requested` bertipe boolean.

**Output (isi nanti):**

```
<TBD: tempel JSON response tiap state — screenshot/output curl>
```

---

## 4. `POST /jobs/{id}/cancel` menghentikan proses yang sedang jalan

**DoD:** cancel benar-benar membuat proses yang sedang jalan berhenti dalam waktu wajar —
dites dengan job import besar yang dibatalkan di tengah jalan.

**Cara bukti:** prasyarat **T6** (job import besar PDC-2 berjalan end-to-end). Alur:
1. Mulai job import besar (mis. banyak file) lewat endpoint PDC-2; catat `job_id`.
2. Saat status `running` dan progress di tengah, panggil cancel.
3. Catat waktu respons cancel, lalu polling `GET /jobs/{id}` tiap ~500ms–1s sampai status
   `cancelled`, catat selisih waktu sampai berhenti.
4. Cek juga cancel pada job terminal & id tak dikenal (poin 7 / D-008).

```bash
# 1) mulai job import besar (endpoint & payload PDC-2 — sesuaikan setelah T4/T6)
curl -s -X POST http://127.0.0.1:8000/media/import \
  -H 'Content-Type: application/json' -d '<TBD: payload PDC-2>'

# 2) cancel di tengah jalan
curl -s -X POST http://127.0.0.1:8000/jobs/<JOB_ID>/cancel

# 3) polling sampai terminal
curl -s http://127.0.0.1:8000/jobs/<JOB_ID>
```

**Output (isi nanti):**

```
<TBD: log/screenshot timestamp cancel → status cancelled; tambahkan selisih waktu (detik)>
```

---

## 5. Job yang di-cancel membersihkan file sementara

**DoD:** job yang di-cancel membersihkan file sementara yang sudah terlanjur dibuat.

**Cara bukti:** dengan skenario cancel di poin 4 (cleanup adalah tanggung jawab modul
pemanggil — D-006), bandingkan isi folder temp/folder tujuan sebelum job dimulai, saat
running, dan sesudah `cancelled`:

```bash
# sebelum job: snapshot
find "<TBD: folder temp/tujuan job>" -type f | sort > /tmp/pdc7_before.txt

# ... jalankan job lalu cancel ...

# sesudah cancelled: snapshot ulang
find "<TBD: folder temp/tujuan job>" -type f | sort > /tmp/pdc7_after.txt
diff -u /tmp/pdc7_before.txt /tmp/pdc7_after.txt
```

**Output (isi nanti):**

```
<TBD: tempel output find sebelum/sesudah + diff; sertakan path folder yang dicek>
```

---

## 6. Partial failure tetap `completed` dengan daftar error per-item

**DoD:** job yang sebagian item-nya gagal tetap `completed` dengan daftar error per-item di
`result`, bukan `failed` total.

**Cara bukti:** pakai job `completed_partial` di poin 3 (atau skenario nyata PDC-2 dengan 1
file rusak di antara file valid — lebih kuat, lengkapi setelah T6), lalu tunjukkan respons
`GET /jobs/{id}`.

```bash
curl -s http://127.0.0.1:8000/jobs/<ID_COMPLETED_PARTIAL>
```

Yang dicek: `status == "completed"`, `progress == 100`, `result.errors` berisi daftar item
gagal.

**Output (isi nanti):**

```
<TBD: tempel JSON result dengan errors per-item (idealnya dari skenario import nyata T6)>
```

---

## 7. 404 yang jelas untuk `job_id` yang tidak ada

**DoD:** 404 yang jelas untuk `job_id` tidak ada, bukan 500.

**Cara bukti:** GET dan POST cancel dengan id acak; harapkan HTTP 404 + format error standar
`{"code": "JOB_NOT_FOUND", "message": ..., "details": {"job_id": ...}}` (D-005). Sekalian
cek cancel job terminal → 200 `{"status": "job_already_finished", "job_status": ...}` (D-008).

```bash
curl -s -i http://127.0.0.1:8000/jobs/00000000-0000-0000-0000-000000000000
curl -s -i -X POST http://127.0.0.1:8000/jobs/00000000-0000-0000-0000-000000000000/cancel

# cancel job yang sudah completed (pakai id dari poin 3)
curl -s -i -X POST http://127.0.0.1:8000/jobs/<ID_COMPLETED>/cancel
```

**Output (isi nanti):**

```
<TBD: tempel HTTP status + body untuk kedua request 404, plus cancel job terminal>
```

---

## 8. Dipakai end-to-end oleh PDC-2 atau PDC-6

**DoD:** minimal 1 modul lain (PDC-2 atau PDC-6) sudah benar-benar memakai modul ini
end-to-end.

**Cara bukti:** bergantung penuh pada **T6** (Arsya). Yang perlu dikumpulkan: link
komentar/PR/log bersama modul pemakai yang menunjukkan alur `create_job` → progress →
selesai/cancel → `GET /jobs/{id}`; plus konfirmasi kontrak ke PDC-2/6/8/9.

**Link bukti (isi nanti):**

```
<TBD: link komentar Issue #13 / PR modul pemakai / log cek integrasi>
```

---

## Checklist umum tim (dijalankan sebelum buka PR akhir)

```bash
# test backend (tidak boleh ada 500; timing_report.md ter-generate)
cd apps/backend && pytest tests/ -v
cat apps/backend/tests/timing_report.md

# smoke test BFF/frontend (bila relevan)
node apps/frontend/tests/smoke-test.js

# pastikan data/ asli tidak berubah/tercemar
git status --short data/
```

**Output (isi nanti):**

```
<TBD: tempel ringkasan hasil pytest + isi timing_report.md>
```

## Status pengisian

| Poin DoD | Bisa dikerjakan sekarang? | Status | Link komentar Issue #13 |
|---|---|---|---|
| 1. Tabel `jobs` lengkap | Ya (T2 sudah merged) | Bukti siap (2026-12-25), belum ditempel ke Issue | — |
| 2. Manager bisa di-import | Snippet ya; bukti pemakai menunggu T6 | Snippet siap (2026-12-25); bukti pemakai menunggu T6 | — |
| 3. `GET /jobs/{id}` per state | Menunggu T4 | Belum | — |
| 4. Cancel menghentikan job | Menunggu T4 + T6 | Belum | — |
| 5. Cleanup file sementara | Menunggu T4 + T6 | Belum | — |
| 6. Partial failure `completed` | Menunggu T4 (sintetis) / T6 (nyata) | Belum | — |
| 7. 404 id tidak ada | Menunggu T4 | Belum | — |
| 8. Dipakai end-to-end PDC-2/PDC-6 | Menunggu T6 | Belum | — |
