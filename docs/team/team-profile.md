# Profil Tim — Kelompok 7 (PDC-7)

## Identitas

| Item | Nilai |
|---|---|
| Kelompok | 7 |
| Kelas | DisC1 (PDC — Parallel & Distributed Computing) |
| Modul | PDC-7 — Job & Progress Infrastruktur |
| Folder kerja | `apps/backend/app/jobs/` |
| Issue modul | [#13 — [PDC-7] Job & Progress Infrastruktur](https://github.com/drestanto/portfolio-organizer/issues/13) |
| Repo fork tim | https://github.com/muriz-dev/portfolio-organizer |
| Repo upstream | https://github.com/drestanto/portfolio-organizer |
| Branch integrasi | `pdc-7` |

## Anggota

| No | Nama | NIM | GitHub | Peran | Sub-tugas |
|---|---|---|---|---|---|
| 1 | Muhamad Rizki | 24110300017 | [@muriz-dev](https://github.com/muriz-dev) | PIC PR akhir ke upstream | T1 kontrak publik, T2 tabel `jobs`, T7 bukti DoD, T8 PR akhir |
| 2 | M. Akbar Al Ghazali | 24110300016 | [@GhazaliPHLX](https://github.com/GhazaliPHLX) | Koordinator internal + implementasi core | T3 `manager.py` |
| 3 | Muhammad Arsya Nurafi | 24110300002 | [@arsya2405](https://github.com/arsya2405) | Kontak koordinasi modul pemakai PDC-2/6/8/9 | T4 `router.py` + registrasi, T6 integrasi end-to-end, distribusi kontrak & koordinasi |
| 4 | Deni Trio Saputra | 24110300009 | [@denisptra](https://github.com/denisptra) | Implementasi test | T5b test endpoint & skenario job |
| 5 | Zuli Priadi | 24110300018 | [@zulisiadmin](https://github.com/zulisiadmin) | Implementasi test | T5a test unit `manager.py` |

> Pemetaan pemilik disetujui tim (dapat ditinjau ulang); detail task di `plan.md`.
> `docs/api/` milik PDC-11 — PDC-7 hanya memasok contoh endpoint lewat T7 (Rizki) dan tidak
> mengubah file `docs/api/`.

## Kontak & koordinasi

- Kanal komunikasi utama tim: **group WhatsApp**.
- Update rutin: lewat **group WhatsApp**, ringkas dan mudah dibaca.
- Koordinator internal: **M. Akbar Al Ghazali** ([@GhazaliPHLX](https://github.com/GhazaliPHLX)).
- Aturan review PR internal: minimal **1 approve anggota lain** (bukan penulis) sebelum merge
  ke `pdc-7`.
- Branch protection `pdc-7` dan `main`: **wajib PR + minimal 1 approval**, force-push dan
  penghapusan branch dilarang (aktif dan terverifikasi; `enforce_admins: false`).
- PIC PR akhir ke upstream: **Muhamad Rizki** ([@muriz-dev](https://github.com/muriz-dev)).
- Kontak koordinasi dengan modul pemakai (PDC-2, PDC-6, PDC-8, PDC-9):
  **Muhammad Arsya Nurafi** ([@arsya2405](https://github.com/arsya2405)).
  Arsya juga bertugas membagikan kontrak PDC-7 ke Issue pemakai, mencatat PIC tiap modul
  pemakai, dan menjadwalkan/melakukan cek integrasi end-to-end.
- Escalation: pertanyaan/blob tentang kontrak ditulis sebagai komentar di
  [Issue #13](https://github.com/drestanto/portfolio-organizer/issues/13), bukan chat pribadi.

### Kontak PIC modul pemakai

| Modul | PIC | Kontak | Status konfirmasi kontrak |
|---|---|---|---|
| PDC-2 (ingest) | TBD | TBD | Belum |
| PDC-6 (export PDF) | Hafiz | 082123568202 | Belum |
| PDC-8 (export package) | Billy | 083897979495 | Belum |
| PDC-9 (import package) | Dimas | 089528701002 | Belum |

## Modul yang dikerjakan

**PDC-7 — Job & Progress Infrastruktur**

- Modul infrastruktur generik untuk semua pekerjaan async: tabel `jobs`, `manager.py`, dan
  router `GET /jobs/{job_id}`, `POST /jobs/{job_id}/cancel`.
- Dipakai oleh: PDC-2 (ingest), PDC-6 (export PDF), PDC-8 (export package), PDC-9 (import package).
- Kontrak yang harus dijaga:
  - `POST /x` → `202 Accepted {"job_id": "..."}` lalu client polling tiap 500ms–1 detik.
  - Status: `queued → running → completed | failed | cancelled`.
  - Job `running` bisa di-cancel; file sementara job yang dibatalkan wajib dibersihkan.
  - Sebagian item gagal tidak menggagalkan seluruh job (`completed` + daftar error per-item).
  - Format error standar: `{"code": "...", "message": "...", "details": {...}}`.
  - Job id tidak ditemukan → 404, bukan 500.
  - Modul pemakai cukup `from app.jobs.manager import ...` tanpa tahu detail SQL.
- Kontrak lengkap: [`module-contract.md`](./module-contract.md).

## Model kolaborasi & akses repo

Model yang disetujui dosen (lihat `decisions.md` D-001):

- **Satu fork tim** (`muriz-dev/portfolio-organizer`) dipakai bersama; semua anggota sudah
  diundang sebagai **collaborator** di fork tim.
- Branch integrasi: `pdc-7` (sudah di-push ke remote fork), dengan branch protection
  **wajib PR + minimal 1 approval** (aktif dan terverifikasi).
- `main` di fork juga diproteksi dengan aturan sama (wajib PR + minimal 1 approval, force-push
  dan deletion dilarang) agar mirror upstream aman; owner tetap bisa sinkronisasi karena
  `enforce_admins: false`.
- Tiap anggota kerja di sub-branch (`pdc-7-<tugas>`) di fork tim, lalu PR internal ke `pdc-7`
  untuk review teman.
- Setelah semua bagian merged, satu PR akhir dibuka dari `muriz-dev:portfolio-organizer:pdc-7`
  ke `drestanto/portfolio-organizer:main` dengan `Closes #13`.
- PIC PR akhir: **Muhamad Rizki**.
- Tidak ada push langsung ke repo upstream.
