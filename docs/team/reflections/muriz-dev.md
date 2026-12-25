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

- Untuk PDC-7, teknik §8 yang relevan adalah **single machine** (app desktop offline, satu
  laptop, tanpa koordinasi antar-mesin) dan **single-writer + WAL mode** di SQLite (lihat
  `PRAGMA journal_mode=WAL` di `app/db.py`). **Process pool** dan **FTS5** tidak diterapkan
  di modul infrastruktur job ini — keduanya milik modul ingest/render (PDC-2/PDC-3) dan
  search (PDC-4). Apakah itu cukup untuk PDC-7 masih ditanyakan ke dosen lewat Issue #13
  (D-002) dan belum final saat draft ini ditulis.
- Yang paling susah dipahami/diterapkan: **menjaga disiplin single-writer + WAL saat `jobs`
  dipakai bersama**. Tiap fungsi `manager.py` membuka dan menutup koneksi sendiri, sementara
  worker job berjalan di thread/process latar dan client polling `GET /jobs/{id}` dari
  proses lain. Ini menuntut koneksi selalu ditutup (`try/finally`), transaksi singkat, dan
  tidak menahan lock lama supaya tidak muncul `SQLITE_BUSY` (perbaikan `conn.close()` di
  commit `fdeb33c` lahir dari review ini).
- **Cancel kooperatif** juga menantang untuk dipahami: manager tidak bisa membunuh paksa
  proses yang sedang jalan; worker harus mengecek `is_cancel_requested(job_id)` secara
  berkala, berhenti, membersihkan file sementara sendiri (D-006), lalu memanggil
  `mark_cancelled`. Kontrak ini harus jelas lintas modul supaya tidak ada yang mengira cancel
  instan atau cleanup ditangani PDC-7.

## 3. Kalau mengulang project ini, apa yang akan saya lakukan berbeda

- **Minta klarifikasi teknik §8 lebih awal**, sebelum mengunci kontrak PDC-7, supaya
  pemetaan teknik wajib ke modul infrastruktur (D-002) tidak menggantung sampai akhir.
- **Mulai koordinasi integrasi (T6) lebih awal** dengan PDC-2/PDC-6 — tidak menunggu router
  selesai — supaya bukti end-to-end dan cancel/cleanup bisa dibuktikan lebih dini.
- **Menjalankan D-013 sejak awal**: update status task di `plan.md`/`progress.md` ikut PR
  implementasi task yang bersangkutan, bukan menyusul setelah papan status tertinggal.
- **Menyiapkan kerangka bukti DoD sejak sebelum task implementasi selesai** (seperti yang
  sekarang dilakukan di T7), agar saat T4–T6 merged tinggal menjalankan perintah dan
  mengisi output tanpa menunggu.
