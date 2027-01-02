# Rencana Kerja PDC-7

Sumber tugas: [Issue #13](https://github.com/drestanto/portfolio-organizer/issues/13) dan
[`apps/backend/app/jobs/README.md`](../../apps/backend/app/jobs/README.md).

Pembagian dipilih **per komponen**: satu pemilik per deliverable, dengan aturan setiap PR
internal ke `pdc-7` minimal 1 reviewer anggota lain (bukan penulis). Pemetaan pemilik disetujui
tim (dapat ditinjau ulang).

## Milestone

Tanggal milestone internal **dikosongkan** (tidak diberi tanggal oleh tim). Yang dicatat hanya
tanggal resmi dan reminder:

- **Tanggal resmi:** Deadline Rabu, 7 Januari 2027, 23:59 WIB — PR modul, bukti DoD di Issue,
  dan refleksi individu tiap anggota harus sudah masuk.
- **Reminder:** update rutin via group WhatsApp (ringkas, cepat dibaca) + perbarui
  `progress.md`; kumpulkan bukti DoD bertahap, jangan menunggu deadline.

| ID | Milestone | Exit criteria | PIC |
|---|---|---|---|
| M0 | Setup & kesepakatan | Collaborators fork tim ditambahkan; branch `pdc-7` di remote fork; branch protection aktif; `module-contract.md` disepakati; pertanyaan teknik PDC dikirim ke Issue #13 | Rizki |
| M1 | Core manager & tabel | Tabel `jobs` siap; semua fungsi `manager.py` jalan; unit test state machine lulus | Rizki + Akbar |
| M2 | Router & kontrak error | `router.py` terdaftar di `app/main.py`; `GET /jobs/{id}` dan `POST /jobs/{id}/cancel` jalan; 404 sesuai format standar | Arsya |
| M3 | Cancel, cleanup, partial failure | Cancel menghentikan job berjalan; cleanup file sementara terbukti; partial failure tetap `completed` dengan error per-item | Arsya |
| M4 | Integrasi modul pemakai | Minimal PDC-2 atau PDC-6 memakai PDC-7 end-to-end; kontrak PDC-7 sudah dikonfirmasi PDC-2/6/8/9 | Arsya |
| M5 | Bukti DoD & PR akhir | Semua bukti DoD ditempel di Issue #13; PR akhir ke upstream dibuka dengan `Closes #13` | Rizki |
| M6 | Review & refleksi | Revisi review dosen selesai; tiap anggota posting refleksi individu sebagai komentar terpisah di Issue #13 | Semua |

## Task breakdown

| ID | Deliverable | Detail | Dependency | Pemilik | Status |
|---|---|---|---|---|---|
| T1 | Kontrak publik PDC-7 | Isi `module-contract.md`: fungsi manager, endpoint, state machine, aturan cancel & cleanup, bentuk result/error | — | Muhamad Rizki | Selesai (`7fc9d41`) |
| T2 | Tabel `jobs` & inisialisasi | Semua kolom dari Issue; inisialisasi terisolasi di modul `app/jobs/` (tidak mengubah `schema.sql` milik PDC-1, tidak menunggu PDC-1 — D-003) | T1 | Muhamad Rizki | Selesai — merged di `pdc-7` via PR #1 (`73d8bd1`, `75ef57f`) |
| T3 | Implementasi `manager.py` | `create_job`, `update_progress`, `mark_completed`, `mark_failed`, `mark_cancelled`, `get_job`, `request_cancel`, `is_cancel_requested`; SQL tersembunyi; serialisasi JSON; `message` diabaikan (D-004) | T2 | M. Akbar Al Ghazali | Selesai — merged di pdc-7 via PR #2 (`fdeb33c`, `a07d819`) |
| T4 | `router.py` + registrasi | `GET /jobs/{job_id}`, `POST /jobs/{job_id}/cancel`, mapping 404, daftarkan router di `app/main.py` | T3 | Muhammad Arsya Nurafi | Selesai — merged di `pdc-7` via PR #6 (`3fb1b89`, `cdcc4ee`) |
| T5a | Test unit `manager.py` | State transition, parsing JSON, `mark_failed`/`mark_cancelled`, `KeyError`, idempotensi | T3 | Zuli Priadi | Menunggu review (`3f2493e`) |
| T5b | Test endpoint & skenario job | GET/POST, 404, cancel flag, partial failure, cleanup; isolasi `PORTFOLIO_DATA_DIR`; `timing_report.md` | T4 | Deni Trio Saputra | Belum |
| T6 | Integrasi & koordinasi pemakai | Minimal PDC-2 atau PDC-6 memakai PDC-7 nyata; bagikan & pastikan konfirmasi kontrak ke PDC-2/6/8/9; catat PIC tiap modul pemakai; jadwalkan/cek integrasi + cancel & cleanup | T4, T5a, T5b | Muhammad Arsya Nurafi | Belum |
| T7 | Bukti DoD & koordinasi Issue | Kumpulkan screenshot/log tiap poin DoD dari pemilik task; tempel di Issue #13; siapkan contoh endpoint untuk PDC-11 (tanpa mengubah `docs/api/`) | T6 | Muhamad Rizki | Belum |
| T8 | PR akhir ke upstream | Buka/pantau PR `muriz-dev:pdc-7` → `drestanto/portfolio-organizer:main`; body `Closes #13`; sinkron upstream | T7 | Muhamad Rizki | Draft PR dibuka — PR #19 (branch bersih `pdc-7-pr`, tanpa `docs/team`) |
| T9 | Refleksi individu | Tiap anggota posting komentar terpisah di Issue #13 sesuai SPEC §12 | M5 | Semua anggota | Belum |
| T10 | Helper swap `library.db` (D-014) | `export_job(job_id)` + `restore_job(snapshot)` di `manager.py`, test `test_jobs_d014.py`, update `module-contract.md`; disepakati PDC-9 di Issue #15 | T3 | Muhamad Rizki | Selesai — merged di `pdc-7` via PR #12 (`9d0a9ac`) |

## Definition of ready (sebelum task mulai)

- Dependency task sudah selesai atau kontraknya sudah disepakati.
- Bentuk output/bukti DoD yang diharapkan jelas.
- Keputusan teknis yang relevan sudah tercatat di `decisions.md`.
- Reviewer internal tersedia.

## Catatan

- Pemetaan pemilik disetujui tim; perubahan disepakati ulang.
- Tanggal milestone internal dikosongkan; hanya tanggal resmi deadline dan reminder yang
  dicatat.
- Setup repo terverifikasi: branch `pdc-7` ada di remote fork dengan branch protection aktif
  (wajib PR + minimal 1 approval).
- Pertanyaan teknik PDC §8 untuk PDC-7 sudah terjawab (D-002): terapkan teknik yang relevan —
  single machine + single-writer/WAL; process pool dan FTS5 tidak relevan untuk modul ini.
- `docs/api/` milik PDC-11; PDC-7 hanya memasok contoh endpoint lewat T7.
