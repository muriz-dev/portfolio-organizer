# Definition of Done — PDC-7

Sumber utama: [Issue #13](https://github.com/drestanto/portfolio-organizer/issues/13) dan
`SPEC.md` §6, §7, §8, §11, §12. Salin ulang checklist resmi di sini agar mudah dicek tim;
kalau Issue berubah, **Issue yang menang**.

## 1. DoD resmi modul PDC-7 (dari Issue #13)

- [ ] Tabel `jobs` dibuat dengan semua kolom:
  `id`, `type`, `status`, `progress`, `result`, `error`, `cancel_requested`, `created_at`.
- [ ] Modul lain bisa `from app.jobs.manager import create_job, update_progress, ...` tanpa
  perlu tahu detail penyimpanannya (SQL tersembunyi di modul ini).
- [ ] `GET /jobs/{id}` mengembalikan status terkini, progress, dan hasil/error sesuai state.
- [ ] `POST /jobs/{id}/cancel` benar-benar membuat proses yang sedang jalan berhenti dalam
  waktu wajar (bukan instan, tapi dalam hitungan detik) — dites dengan job import besar yang
  dibatalkan di tengah jalan.
- [ ] Job yang di-cancel membersihkan file sementara yang sudah terlanjur dibuat (koordinasi
  dengan modul pemanggil, misal PDC-2/PDC-6, untuk cleanup di tempat yang tepat).
- [ ] Job yang sebagian item-nya gagal tetap `completed` dengan daftar error per-item di
  `result`, bukan `failed` total karena 1 item bermasalah.
- [ ] 404 yang jelas untuk `job_id` yang tidak ada, bukan 500.
- [ ] Minimal 1 modul lain (PDC-2 atau PDC-6) sudah benar-benar memakai modul ini end-to-end
  sebagai bukti kontraknya cukup jelas dipakai orang lain.

## 2. Checklist umum tim (dari SPEC/CONTRIBUTING)

- [ ] Implementasi hanya di folder modul (`apps/backend/app/jobs/`); tabel `jobs`
  diinisialisasi sendiri oleh modul (D-003) dan tidak mengedit `schema.sql` milik PDC-1.
- [ ] Router baru terdaftar di `app/main.py` (D-010; hanya baris router jobs, koordinasi lewat
  Issue #13).
- [ ] Status job sesuai state machine: `queued → running → completed | failed | cancelled`.
- [ ] Endpoint async membalas `202 Accepted {"job_id": "..."}` (sesuai SPEC §6).
- [ ] Error memakai format standar `{"code": "...", "message": "...", "details": {...}}`.
- [ ] `GET /jobs/{id}` untuk id tak dikenal → 404 yang jelas, bukan 500 (D-005).
- [ ] `is_cancel_requested` dicek berkala oleh worker; job cancel memanggil `mark_cancelled`.
- [ ] `pytest tests/ -v` lulus dan `tests/timing_report.md` terbentuk.
- [ ] Smoke test BFF/frontend tidak rusak bila dijalankan (bila relevan).
- [ ] No endpoint crash 500 pada smoke test.
- [ ] Tidak ada data asli di `data/` yang tercemar oleh test (test pakai `PORTFOLIO_DATA_DIR`
  sementara).
- [ ] Commit message diawali `[PDC-7]`.
- [ ] PR dibuka ke upstream dengan judul `[PDC-7] ...` dan body `Closes #13`.

## 3. Bukti yang wajib ditempel di Issue #13

| DoD | Cara membuktikan | Bentuk bukti |
|---|---|---|
| Tabel `jobs` lengkap | Jalankan test / show schema | Output test / snippet `PRAGMA table_info(jobs)` |
| Import manager dipakai modul lain | Snippet import + test integrasi | Log test / screenshot |
| `GET /jobs/{id}` status/progress/result/error | Request curl/Swagger per state | Screenshot / JSON output |
| Cancel menghentikan proses | Job import besar dibatalkan di tengah jalan | Screenshot / log dengan perubahan status jadi `cancelled` |
| Cleanup file sementara | Bandingkan isi folder sebelum/sesudah cancel | Log / screenshot folder |
| Partial failure tetap `completed` | Job dengan 1+ item gagal | JSON `result` berisi error per-item |
| 404 job tidak ada | Request id acak | Screenshot / output |
| Dipakai end-to-end PDC-2/PDC-6 | Integrasi nyata / bukti dari modul pemakai | Link komentar/screenshot bersama modul tersebut |

## 4. Checklist refleksi individu (SPEC §12)

Setiap anggota menulis **komentar sendiri** di Issue #13, diawali namanya, berisi minimal:

- Bagian mana dari modul yang dikerjakan sendiri.
- Teknik PDC wajib (§8) mana yang paling susah dipahami/diterapkan dan alasannya.
- Kalau mengulang project ini, apa yang akan dilakukan berbeda.

Kebijakan draft: tulis draft dulu di `docs/team/reflections/<username>.md`, lalu posting versi
final sebagai komentar terpisah di Issue #13.

## 5. Catatan dependency

- DoD terakhir (dipakai end-to-end oleh PDC-2 atau PDC-6) bergantung pada kelompok lain.
- PDC-8 dan PDC-9 juga memakai PDC-7 (job export/import package), jadi kontrak API dikoordinasikan
  ke keempat modul pemakai: PDC-2, PDC-6, PDC-8, PDC-9.
- Muhammad Arsya Nurafi bertanggung jawab membagikan kontrak PDC-7 ke Issue pemakai, memastikan
  konfirmasi, mencatat PIC tiap modul pemakai, dan menjadwalkan/melakukan cek integrasi
  end-to-end. Waktu cek integrasi ditentukan Arsya dan dicatat di `progress.md` (milestone M4;
  tanggal milestone internal tidak diisi).
- Tabel `jobs` tidak perlu dikoordinasikan dengan PDC-1 karena diinisialisasi terisolasi di
  `app/jobs/` (D-003).
