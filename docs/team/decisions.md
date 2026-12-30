# Log Keputusan Tim — PDC-7

Catat keputusan internal tim di sini supaya tidak lupa dan gampang ditelusuri. Format singkat:
tanggal, topik, status, keputusan/alasan, link bukti (issue/komentar/PR).

## D-001 — Model kolaborasi fork

- **Tanggal**: 2026-12-22
- **Status**: Diterima — dosen membolehkan model fork tim + collaborators
- **Keputusan**: Memakai satu fork tim (`muriz-dev/portfolio-organizer`) sebagai repo
  integration bersama:
  1. Keempat anggota lain ditambahkan sebagai collaborator di fork tim (punya akses push ke
     branch di fork).
  2. Branch `pdc-7` di fork tim jadi integration branch.
  3. Tiap anggota kerja di sub-branch masing-masing (mis. `pdc-7/job-manager`, `pdc-7/router`)
     — konvensi nama diubah oleh D-012 menjadi `pdc-7-<nama-tugas>`
     lalu buka PR internal ke branch `pdc-7` di fork tim untuk review teman.
  4. Setelah semua sub-branch merged, satu PR akhir dari `muriz-dev:portfolio-organizer:pdc-7`
     ke `drestanto/portfolio-organizer:main` dengan judul `[PDC-7] ...` dan body `Closes #13`.
- **Alasan**: satu modul dinilai lewat satu PR; fork tim dengan collaborators lebih sederhana
  daripada dua lapis PR, tetap tanpa push langsung ke repo utama.
- **Bukti**: konfirmasi dosen diterima; bukti eksplisit tidak diperlukan.

## D-002 — Teknik PDC wajib §8 untuk PDC-7

- **Tanggal**: 2026-12-22, diputuskan 2026-12-25
- **Status**: Diterima — 4 teknik PDC §8 berlaku untuk semua kelompok, tetapi tiap kelompok
  cukup menerapkan teknik yang relevan (kelompok yang tidak menerapkan teknik apa pun pun
  diperbolehkan). PDC-7 memilih teknik yang relevan saja.
- **Latar belakang**: SPEC §8 mewajibkan 4 teknik PDC (process pool/data parallelism, single
  machine, FTS5 indexing, single-writer + WAL). PDC-7 adalah infrastruktur job/antrean; tidak
  jelas apakah process pool dan FTS5 harus diterapkan di modul ini atau cukup teknik yang
  relevan.
- **Keputusan**: Teknik yang diterapkan/didokumentasikan di PDC-7:
  1. **Single machine** — app offline tanpa server hosted dan PDC-7 hanya infrastruktur job
     lokal, sehingga tidak ada mesin lain untuk dikoordinasi. Justifikasi ditulis di dokumen
     modul.
  2. **Single-writer + WAL mode di SQLite** — sudah aktif lewat `app/db.py`
     (`get_connection()` menjalankan `PRAGMA journal_mode=WAL`) dan semua operasi tulis
     `app/jobs/manager.py` buka-tutup koneksi per operasi (tidak menyimpan state di memori).

  Teknik yang **tidak** diterapkan di PDC-7:
  - **Process pool / data parallelism** — tidak ada kerja CPU-heavy (hashing, generate
    thumbnail, render) di modul ini; itu tanggung jawab modul pemakai (PDC-2/PDC-3). Worker
    job berjalan di process/thread milik modul pemanggil.
  - **FTS5 indexing** — tidak ada fitur pencarian di PDC-7; pencarian/indexing milik PDC-4.
- **Alasan**: PDC-7 murni infrastruktur state job/progress. Memaksakan process pool atau FTS5
  tidak relevan dan hanya menambah kompleksitas tanpa manfaat; dua teknik yang relevan sudah
  terpenuhi.
- **Bukti**: `apps/backend/app/db.py` (`PRAGMA journal_mode=WAL`), `apps/backend/app/jobs/manager.py`
  (single-writer per operasi); jawaban dosen 2026-12-25.

## D-003 — Isolasi tabel `jobs`

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: Tabel `jobs` diinisialisasi dan dimiliki penuh oleh modul `app/jobs/`
  (`CREATE TABLE IF NOT EXISTS ...`), terisolasi supaya tidak bentrok dan tidak menunggu
  perubahan dari kelompok lain. `app/models/schema.sql` milik PDC-1 **tidak diubah**.
- **Alasan**: menghindari konflik lintas modul dan ketergantungan pada timeline PDC-1;
  `app/jobs/` sudah memuat DDL-nya sendiri sesuai Issue #13.

## D-004 — Parameter `message` pada `update_progress` diabaikan

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: `update_progress(job_id, percent, message=None)` tetap menerima parameter
  `message` agar signature sesuai Issue, tetapi nilainya tidak disimpan. Tabel `jobs` tidak
  punya kolom `message` dan DoD tidak memintanya.
- **Alasan**: menjaga skema tetap sesuai kontrak Issue; menghindari kolom tambahan yang tidak
  diperlukan.

## D-005 — Cancel untuk `job_id` tidak dikenal → 404

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: `GET /jobs/{job_id}` dan `POST /jobs/{job_id}/cancel` untuk `job_id` yang
  tidak ada sama-sama membalas **404** dengan format error standar (`code: JOB_NOT_FOUND`),
  bukan 200 dan bukan 500. `request_cancel` di manager melempar `KeyError` untuk id tak dikenal,
  router memetakannya ke 404.
- **Alasan**: id yang tidak dikenali memang bukan job yang valid; konsisten dengan DoD
  "404 yang jelas untuk job_id yang tidak ada".

## D-006 — Cleanup file sementara oleh modul pemanggil

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: Modul pemanggil (PDC-2, PDC-6, PDC-8, PDC-9) memiliki dan bertanggung jawab
  membersihkan file sementaranya. PDC-7 tidak melacak path temp. Worker mengecek
  `is_cancel_requested(job_id)` berkala; kalau `true`, berhenti, membersihkan file yang sudah
  dibuat (mis. di blok `finally`/cleanup-nya sendiri), lalu memanggil `mark_cancelled(job_id)`.
- **Alasan**: PDC-7 generik tidak tahu struktur folder temp tiap modul; sesuai Issue
  ("koordinasi dengan modul pemanggil untuk cleanup di tempat yang tepat") tanpa API tambahan.

## D-007 — Bentuk JSON final & field `GET /jobs/{id}`

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: Response `GET /jobs/{id}` selalu berisi `id`, `type`, `status`, `progress`
  (0–100), `result`, `error`, `cancel_requested` (bool), `created_at`.
  - `result` = `null` kecuali status `completed`; objek bebas milik modul pemanggil (PDC-7
    menyimpan JSON opaque). Untuk partial failure, status tetap `completed` dan daftar error
    per-item ada di dalam `result` (mis. `result.errors`).
  - `error` = `null` kecuali status `failed`; format `{"code", "message", "details"}`.
  - `message` dari `update_progress` tidak dikembalikan (diabaikan, D-004).
- **Alasan**: konsisten dengan fungsi `get_job()` dan DoD (status, progress, hasil/error sesuai
  state), tanpa menambah kontrak yang tidak diminta Issue.

## D-008 — Idempotensi cancel & job terminal

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**:
  - Cancel berulang pada job aktif: flag tetap 1, balas 200
    `{"status": "cancel_requested"}` (idempoten).
  - Job sudah terminal (`completed`/`failed`/`cancelled`): tidak ada perubahan
    state/progress/result/error maupun flag; balas 200
    `{"status": "job_already_finished", "job_status": "<status>"}` (bukan error/409).
  - Cancel id tak dikenal tetap 404 (D-005).
- **Alasan**: cancel adalah aksi idempoten dan aman dipanggil berulang; job terminal tidak boleh
  diubah statusnya.

## D-009 — Konvensi `job_type`

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: lowercase snake_case. Tipe awal: `media_import` (PDC-2), `pdf_export`
  (PDC-6), `package_export` (PDC-8), `package_import` (PDC-9). Disimpan apa adanya tanpa
  validasi daftar tertutup; tipe baru diumumkan di Issue #13 dan dicatat di
  `module-contract.md`.
- **Alasan**: konsisten lintas modul pemakai, tetapi tetap fleksibel untuk kebutuhan baru.

## D-010 — Registrasi router di `app/main.py`

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**: `app/jobs/router.py` mendefinisikan
  `router = APIRouter(prefix="/jobs", tags=["jobs"])`. Di `app/main.py` tambah 2 baris:
  `from app.jobs.router import router as jobs_router` dan `app.include_router(jobs_router)`.
  Dikerjakan di sub-branch pemilik T4 (Arsya) dan diumumkan di Issue #13; hanya menyentuh
  baris router jobs, tanpa mengubah router modul lain.
- **Alasan**: `app/main.py` memang tempat registrasi router modul (komentar TODO di file itu);
  perubahan minimal untuk menghindari konflik dengan kelompok lain.

## D-011 — Tata kelola tim & repo

- **Tanggal**: 2026-12-22
- **Status**: Diterima
- **Keputusan**:
  - Semua anggota diundang sebagai collaborator di fork tim; branch integrasi `pdc-7`.
  - Branch protection `pdc-7` dan `main`: **wajib PR + minimal 1 approval**, force-push dan
    penghapusan branch dilarang (`enforce_admins: false` agar owner bisa sinkronisasi `main`
    dengan upstream).
  - Koordinator internal: **M. Akbar Al Ghazali**; PIC PR akhir: **Muhamad Rizki**.
  - Update rutin tim lewat **group WhatsApp**, ringkas dan cepat dibaca.
  - Pemetaan pemilik task di `plan.md` disetujui (dapat ditinjau ulang).
  - Tanggal milestone internal dikosongkan; hanya deadline resmi (7 Jan 2027, 23:59 WIB) dan
    reminder yang dicatat.
  - Kontrak PDC-7 dibagikan & dikonfirmasi ke PDC-2/6/8/9 oleh **Muhammad Arsya Nurafi**;
    Arsya juga mencatat PIC tiap modul pemakai dan menjadwalkan cek integrasi.
  - Refleksi individu ditulis dulu sebagai draft di `docs/team/reflections/`, lalu diposting.
  - `docs/api/` tetap milik PDC-11; PDC-7 hanya memasok contoh endpoint (T7).
  - Kode kelas: **DisC1**.

## D-012 — Konvensi nama sub-branch `pdc-7-<nama-tugas>`

- **Tanggal**: 2026-12-24
- **Status**: Diterima — mengganti konvensi `pdc-7/<nama-tugas>` di D-001
- **Keputusan**: Sub-branch per tugas memakai prefiks tanpa slash, yaitu `pdc-7-<nama-tugas>`
  (mis. `pdc-7-job-manager`, `pdc-7-router`, `pdc-7-jobs-table`). Branch integrasi tetap
  `pdc-7`; branch protection dan alur PR internal ke `pdc-7` tidak berubah.
- **Alasan**: git menolak pembuatan ref `refs/heads/pdc-7/<nama-tugas>` selama
  `refs/heads/pdc-7` ada (D/F conflict: nama ref tidak boleh sekaligus menjadi file dan
  direktori). Bentuk `pdc-7/<nama-tugas>` hanya bisa dipakai dengan mengganti nama branch
  integrasi, yang berarti membuat ulang branch protection dan mengubah alur PR yang sudah
  disepakati dosen.

## D-013 — Update status task di docs ikut di PR task

- **Tanggal**: 2026-12-24
- **Status**: Diterima
- **Keputusan**:
  - Perubahan status task di `plan.md`/`progress.md` beserta baris log koordinasi dikerjakan
    sekaligus di PR implementasi task yang bersangkutan, bukan lewat PR dokumentasi terpisah.
  - Baris status merujuk ke PR (`PR #N`) dan commit implementasi; merge commit SHA opsional,
    tidak perlu dikejar setelah merge.
  - PR dokumentasi yang terlanjur dibuka (mis. PR #3 untuk T3) boleh di-merge sebagai
    transisi; konvensi ini berlaku untuk task berikutnya.
  - Semua perubahan ke `pdc-7` tetap lewat PR + minimal 1 approval (D-011). Kemampuan owner
    mem-bypass proteksi (`enforce_admins: false`) dan force-push bukan jalur kerja normal;
    collaborator role `write` tidak bisa push langsung maupun force-push ke `pdc-7`
    (`allow_force_pushes: false`).
- **Alasan**: PR task jadi atomik (kode + status + bukti dalam satu siklus review), tidak
  perlu PR dokumentasi terpisah yang menambah approval, dan tidak bergantung pada akses
  admin. Konflik kecil di `plan.md`/`progress.md` cukup dihindari dengan hanya menyentuh
  baris task sendiri dan append satu baris di log koordinasi.

## D-014 — Menjaga status job `package_import` saat PDC-9 swap `library.db`

- **Tanggal**: 2026-12-28, disepakati 2026-12-30
- **Status**: Diterima — PDC-9 setuju semua (Issue #15, 2026-12-30)
- **Masukan PDC-9**: PDC-9 membuat fallback in-memory di `job_adapter.py` dengan 8 nama
  fungsi yang sama seperti `app/jobs/manager.py` (`create_job`, `update_progress`,
  `mark_completed`, `mark_failed`, `mark_cancelled`, `get_job`, `request_cancel`,
  `is_cancel_requested`) dan meminta dikabari kalau ada perubahan nama/signature serta
  masukan soal menjaga status job setelah `library.db` di-swap.
- **Gap**: tabel `jobs` disimpan di `library.db` yang sama (`app/db.py` → `DB_PATH`). Job
  `package_import` (PDC-9) menukar `library.db` lama dengan snapshot dari package saat swap.
  Tanpa penanganan khusus, row job `package_import` ikut hilang: `GET /jobs/{job_id}` jadi
  404 setelah swap, dan `mark_completed`/`mark_failed`/`mark_cancelled` setelah swap hanya
  `UPDATE` 0 row (no-op, tanpa error). Fallback in-memory PDC-9 tidak menutup gap ini selama
  router PDC-7 membaca tabel `jobs` di SQLite.
- **Usulan**: snapshot row job yang sedang berjalan (kolom `jobs`, termasuk
  `cancel_requested`) sebelum swap, lalu tulis balik row yang sama (`job_id` sama) ke
  `library.db` baru setelah swap sukses. Karena kontrak melarang modul lain menulis SQL ke
  tabel `jobs` (D-003/`module-contract.md` §2), helper-nya disediakan PDC-7 di
  `manager.py` — nama placeholder `export_job(job_id)` / `restore_job(snapshot)`, belum
  diputuskan. Setelah restore, worker PDC-9 tetap mengecek `is_cancel_requested(job_id)`
  sebelum lanjut (cancel yang sudah diminta harus dihormati, bukan langsung swap). Catatan
  teknis untuk swap: karena SQLite WAL, pastikan checkpoint (`wal_checkpoint(TRUNCATE)`)
  dan tangani file `-wal`/`-shm` sebelum memindahkan `library.db`.
- **Kesepakatan final (2026-12-30, PDC-9 di Issue #15)**:
  1. Helper final di `app/jobs/manager.py`: `export_job(job_id) -> dict` (snapshot raw row
     semua kolom, `KeyError` untuk id tak dikenal) dan `restore_job(snapshot: dict) -> None`
     (`INSERT OR REPLACE` + `init_jobs_table()`), diimplementasikan di PR #12.
  2. Tidak perlu fallback in-memory di router; PDC-9 menjalankan urutan
     `is_cancel_requested()` → `export_job()` → `swap_in()` → segera `restore_job()`
     (rename folder hitungan ms; swap gagal otomatis rollback ke DB lama).
  3. PDC-9 sudah menerapkan `wal_checkpoint(TRUNCATE)` + `conn.close()` sebelum rename di
     `swap_fs.py`, plus retry & rollback.
  4. `restore_job()` selalu dipanggil sebelum `mark_completed`/`mark_failed`/`mark_cancelled`,
     jadi update setelah swap tidak menjadi no-op.
- **Alasan**: status job harus bertahan melewati swap supaya kontrak polling `GET
  /jobs/{id}` (SPEC.md §6) tetap berlaku sampai job `completed`; hanya row job yang
  dipertahankan, data lama tetap diganti penuh sesuai SPEC.md §5.
- **Bukti/confidence**: gap terverifikasi dari `app/db.py` (`DB_PATH = DATA_DIR /
  "library.db"`, `PRAGMA journal_mode=WAL`) dan `app/jobs/schema.py` (tabel `jobs` di DB
  yang sama); kesepakatan PDC-9:
  https://github.com/drestanto/portfolio-organizer/issues/15#issuecomment-8218674612 ;
  implementasi helper + test:
  https://github.com/muriz-dev/portfolio-organizer/pull/12 (commit `9d0a9ac`).

## Pertanyaan teknis terbuka

- Tidak ada saat ini — D-014 sudah diterima (2026-12-30).
