# Refleksi Individu — Muhamad Rizki

- **Nama**: Muhamad Rizki
- **NIM**: 24110300017
- **GitHub**: [@muriz-dev](https://github.com/muriz-dev)
- **Modul**: PDC-7 — Job & Progress Infrastruktur

> Draft ini belum untuk dikumpulkan. Setelah selesai, salin/tulis ulang sebagai **komentar
> terpisah** di [Issue #13](https://github.com/drestanto/portfolio-organizer/issues/13),
> diawali namamu.

## 1. Bagian mana dari modul ini yang saya kerjakan sendiri

- **T1 — Kontrak publik PDC-7**: menyusun `docs/team/module-contract.md` (`7fc9d41`) berisi
  API `app/jobs/manager.py`, state machine job, endpoint `GET /jobs/{id}` dan
  `POST /jobs/{id}/cancel`, aturan cancel & cleanup (D-006/D-008), serta dokumentasi kerja
  tim (`decisions.md`, `plan.md`, `progress.md`, `ways-of-working.md`).
- **T2 — Tabel `jobs` & inisialisasi**: membuat DDL terisolasi di `app/jobs/schema.py`
  beserta `init_jobs_table()` (`75ef57f`), merged lewat PR #1 (`73d8bd1`); tidak mengubah
  `app/models/schema.sql` milik PDC-1 (D-003).
- **T7 — Bukti DoD** (sedang jalan): menyusun kerangka perintah pembuktian tiap poin DoD di
  `docs/team/dod-evidence.md` dan mengisi bukti yang sudah tersedia — output
  `PRAGMA table_info(jobs)` (8 kolom) dan snippet import `app.jobs.manager` — lewat PR #5
  (`8239d27`). Poin lain menunggu T4 (router) dan T6 (integrasi).
- **Peran koordinasi**: menyiapkan model fork tim dan branch protection, mencatat keputusan
  D-012 (konvensi `pdc-7-<tugas>`) dan D-013 (update status ikut PR task), serta menjalankan
  review/merge PR internal. PIC PR akhir ke upstream (T8) belum dikerjakan karena menunggu
  T4–T6.
- Catatan: implementasi `manager.py` (T3) dikerjakan Akbar, `router.py` (T4) oleh Arsya,
  test (T5a/T5b) oleh Zuli/Deni, dan integrasi modul pemakai (T6) oleh Arsya — bukan bagian
  yang saya kerjakan.

## 2. Teknik PDC wajib (§8) yang paling susah dipahami/diterapkan, dan kenapa

- TBD

## 3. Kalau mengulang project ini, apa yang akan saya lakukan berbeda

- TBD
