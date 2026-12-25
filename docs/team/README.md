# Dokumentasi Tim — Kelompok 7 / PDC-7

Dokumen di folder ini adalah **kesepakatan internal tim** (cara kerja, pembagian tugas, catatan
keputusan, rencana). Kontrak resmi project tetap di luar folder ini dan **mengikat**:

| Sumber resmi | Isi |
|---|---|
| [`SPEC.md`](../../SPEC.md) | Kontrak tunggal: produk, arsitektur, data model, API, teknik wajib, refleksi individu |
| [`CONTRIBUTING.md`](../../CONTRIBUTING.md) | Setup dan alur fork → branch → PR → bukti DoD |
| [Issue #13](https://github.com/drestanto/portfolio-organizer/issues/13) | Tugas, DoD resmi, dan tempat koordinasi + refleksi PDC-7 |
| [`apps/backend/app/jobs/README.md`](../../apps/backend/app/jobs/README.md) | Panduan implementasi modul PDC-7 |

Kalau isi dokumen internal bertentangan dengan sumber resmi, **sumber resmi yang menang**.

## Peta dokumen

| File | Isi | Status |
|---|---|---|
| [`team-profile.md`](./team-profile.md) | Identitas tim, anggota, link repo/issue, model kolaborasi | Terisi |
| [`ways-of-working.md`](./ways-of-working.md) | Alur kerja harian, konvensi git, PR, review, koordinasi | Terisi |
| [`definition-of-done.md`](./definition-of-done.md) | Checklist DoD resmi + checklist umum + bukti | Terisi |
| [`dod-evidence.md`](./dod-evidence.md) | Kerangka perintah & placeholder bukti tiap poin DoD (T7) | Kerangka siap; output diisi setelah T4–T6 |
| [`plan.md`](./plan.md) | Task breakdown per komponen + milestone M0–M6 | Pemilik disetujui; tanggal milestone dikosongkan + deadline/reminder |
| [`progress.md`](./progress.md) | Papan status, blocker, checklist bukti DoD, log koordinasi | Diisi saat kerja |
| [`module-contract.md`](./module-contract.md) | Kontrak publik PDC-7 untuk modul pemakai | Disepakati tim |
| [`decisions.md`](./decisions.md) | Log keputusan tim | D-001–D-013 diterima |
| [`reflections/`](./reflections/) | Template/draft refleksi individu tiap anggota | Draft siap, isi nanti |

## Identitas singkat

- **Modul**: PDC-7 — Job & Progress Infrastruktur
- **Kode kelas**: DisC1
- **Folder kerja**: `apps/backend/app/jobs/`
- **Issue**: https://github.com/drestanto/portfolio-organizer/issues/13
- **Repo fork tim**: https://github.com/muriz-dev/portfolio-organizer
- **Repo upstream**: https://github.com/drestanto/portfolio-organizer
- **Deadline resmi**: Rabu, 7 Januari 2027, 23:59 WIB

## Status setup & tindak lanjut

Sudah beres: semua anggota collaborator di fork tim; branch `pdc-7` ada di remote fork; branch
protection aktif (wajib PR + minimal 1 approval); role/koordinator/check-in/kontrak teknis
sudah dicatat; `docs/team/` sudah di-commit dan di-push ke `pdc-7`.

Yang masih perlu dilengkapi:

1. **D-002 sudah diputuskan** — PDC-7 menerapkan teknik PDC §8 yang relevan (single machine,
   single-writer + WAL); process pool dan FTS5 tidak relevan untuk modul ini (lihat
   `decisions.md`).
2. **Data operasional** — status task/link commit/PR, blocker, bukti DoD, log koordinasi
   (di `progress.md`), dan isi refleksi individu diisi selama/akhir pengerjaan.

## Cara update dokumen ini

- Ubah lewat commit biasa dengan awalan `[PDC-7]` dan ikut di PR modul; update status task
  wajib ikut PR task-nya (D-013), PR dokumentasi terpisah hanya bila memang perlu.
- Jangan menyalin ulang kontrak `SPEC.md`/`docs/api/`; cukup tautkan dan rangkum keputusan tim.
