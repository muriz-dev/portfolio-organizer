# Papan Progress PDC-7

Status task mengacu ke ID di [`plan.md`](./plan.md). Update setiap ada perubahan nyata; jangan
mencentang tanpa link bukti.

## Status task

| ID | Task | Pemilik | Status | Link commit/PR | Blocker |
|---|---|---|---|---|---|
| T1 | Kontrak publik PDC-7 | Rizki | Selesai | `7fc9d41` (`module-contract.md`) | — |
| T2 | Tabel `jobs` & inisialisasi | Rizki | Selesai — merged di `pdc-7` via PR #1 | `75ef57f` (`app/jobs/schema.py`), merge `73d8bd1` | — |
| T3 | `manager.py` | Akbar | Selesai — merged di `pdc-7` via PR#2 | `fdeb33c` (`app/jobs/manager.py`), merge `a07d819` | — |
| T4 | `router.py` + registrasi | Arsya | Selesai — merged di `pdc-7` via PR #6 | `3fb1b89` (`app/jobs/router.py`), merge `cdcc4ee` | — |
| T5a | Test unit `manager.py` | Zuli | Menunggu review | [`3f2493e`](https://github.com/muriz-dev/portfolio-organizer/commit/3f2493e2a332d9cd87fdcf371ed0f75ad01a4857) (8 tes lulus) | — |
| T5b | Test endpoint & skenario job | Deni | Belum | — | — |
| T6 | Integrasi & koordinasi pemakai | Arsya | Belum | — | — |
| T7 | Bukti DoD & koordinasi Issue | Rizki | Belum | — | — |
| T8 | PR akhir ke upstream | Rizki | Draft PR dibuka | [PR #19](https://github.com/drestanto/portfolio-organizer/pull/19) (`pdc-7-pr`, `611cefe`) | Menunggu bukti DoD + refleksi sebelum ready |
| T9 | Refleksi individu | Semua | Belum | — | — |
| T10 | Helper swap `library.db` (D-014) | Rizki | Selesai — merged di `pdc-7` via PR #12 | `9d0a9ac` (`export_job`/`restore_job` + test) | — |

## Blocker / pertanyaan terbuka

| Tanggal | Topik | Status | PIC | Tindak lanjut |
|---|---|---|---|---|
| 2026-12-22 | D-002 (teknik PDC §8) | Selesai | Tim / dosen | Diterima (2026-12-25): terapkan teknik relevan — single machine + single-writer/WAL; process pool/FTS5 tidak relevan untuk PDC-7 |
| 2026-12-28 | D-014: status job `package_import` saat PDC-9 swap `library.db` | Selesai — disepakati PDC-9 di Issue #15 (2026-12-30) | Rizki | PDC-9 setuju semua; helper final `export_job(job_id)` + `restore_job(snapshot)` diimplementasikan + test + kontrak diperbarui (PR #12); lihat [komentar PDC-9](https://github.com/drestanto/portfolio-organizer/issues/15#issuecomment-8218674612) |

## Checklist bukti DoD (Issue #13)

| DoD | Bukti yang dibutuhkan | Status | Link komentar Issue |
|---|---|---|---|
| Tabel `jobs` lengkap | Output test / `PRAGMA table_info(jobs)` | Belum | — |
| Manager dipakai modul lain | Log test import + integrasi | Belum | — |
| `GET /jobs/{id}` status/progress/result/error | Screenshot/JSON per state | Belum | — |
| Cancel menghentikan job | Screenshot/log status jadi `cancelled` | Belum | — |
| Cleanup file sementara | Log/screenshot folder sebelum-sesudah | Belum | — |
| Partial failure tetap `completed` | JSON `result` berisi error per-item | Belum | — |
| 404 id tidak ada | Screenshot/output request | Belum | — |
| Dipakai end-to-end PDC-2/PDC-6 | Link komentar/bukti bersama modul pemakai | Belum | — |

## Log koordinasi

| Tanggal | Topik | Hasil / aksi | PIC | Link |
|---|---|---|---|---|
| 2026-12-22 | Setup repo & branch `pdc-7` | Branch `pdc-7` di-push ke remote fork; branch protection aktif: wajib PR + minimal 1 approval | Rizki | — |
| 2026-12-22 | Dokumentasi tim | `docs/team/` di-commit dan di-push ke branch `pdc-7` (commit `7fc9d41`) | Rizki | — |
| 2026-12-22 | Branch protection `main` | `main` di fork diproteksi: wajib PR + minimal 1 approval, force-push/hapus branch dilarang | Rizki | — |
| 2026-12-24 | T1 & T2 | T1 ditandai selesai (`7fc9d41`); T2 implementasi DDL `jobs` + `init_jobs_table()` di `app/jobs/schema.py` (`75ef57f`), sub-branch `pdc-7-jobs-table` (sesuai D-012; git menolak branch `pdc-7/...` saat `pdc-7` ada) | Rizki | — |
| 2026-12-24 | T2 merged | PR #1 (`[PDC-7] T2: jobs table DDL and init helper`) di-approve GhazaliPHLX lalu di-merge ke `pdc-7` (`73d8bd1`) | Rizki | https://github.com/muriz-dev/portfolio-organizer/pull/1 |
| 2026-12-24 | T3 merged | PR #2 (`[PDC-7] T3:  Manager.py, Job functions, and JSON Serialization`) di-approve muriz-dev lalu di-merge ke `pdc-7` (`a07d819`) | Akbar | https://github.com/muriz-dev/portfolio-organizer/pull/2 |
| 2026-12-28 | T4 perbaikan review | `router.py` cancel tidak lagi memanggil `mark_cancelled` (cukup `cancel_requested=1`, worker yang menandai `cancelled`); PR #6 diperbarui | Rizki | https://github.com/muriz-dev/portfolio-organizer/pull/6 |
| 2026-12-28 | T4 merged | PR #6 (`[T4 / D-010] Registrasi router di app/main.py`) di-merge ke `pdc-7` (`cdcc4ee`) | Rizki | https://github.com/muriz-dev/portfolio-organizer/pull/6 |
| 2026-12-29 | D-014 draft merged | PR #9 (`[PDC-7] Record D-014 draft: preserve package_import job across library.db swap`) di-approve GhazaliPHLX lalu di-merge ke `pdc-7` (`700d3b2`); catatan review non-blocking (jendela swap, swap file saat koneksi hidup, `update_progress` no-op) ditambahkan sebagai komentar PR | Rizki | https://github.com/muriz-dev/portfolio-organizer/pull/9 |
| 2026-12-30 | D-014 diterima & helper | PDC-9 setuju semua di Issue #15 ([komentar](https://github.com/drestanto/portfolio-organizer/issues/15#issuecomment-8218674612)); `export_job`/`restore_job` + test ditambahkan di `manager.py`, kontrak diperbarui; D-014 jadi Diterima | Rizki | https://github.com/muriz-dev/portfolio-organizer/pull/12 |
| 2026-12-30 | PR akhir ke upstream (draft) | PR #19 (`[PDC-7] Job & Progress Infrastructure`) dibuka sebagai draft dari branch bersih `pdc-7-pr` (berbasis `upstream/main` + 5 file modul, tanpa `docs/team`), body `Closes #13`; test backend 21 passed | Rizki | https://github.com/drestanto/portfolio-organizer/pull/19 |
