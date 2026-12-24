# Cara Kerja Tim — PDC-7

Dokumen ini merangkum alur kerja resmi dari `CONTRIBUTING.md` + `SPEC.md` dan menambahkan
kesepakatan internal tim.

## 1. Aturan dasar (mengikat dari repo pusat)

- Jangan edit file di folder modul kelompok lain.
- Jangan edit `SPEC.md` atau `docs/api/` sepihak. Butuh perubahan kontrak → buka issue di repo
  utama dulu, tunggu didiskusikan.
- Semua pertanyaan/perubahan kontrak ditulis sebagai komentar di Issue #13, bukan di chat
  terpisah.
- Commit message diawali kode modul: `[PDC-7] ...`.
- Jangan taruh logic bisnis di `apps/backend/app/main.py`; logic modul di `app/jobs/`.

## 2. Ritme kerja harian

1. Ambil perubahan terbaru dari upstream sebelum mulai sesi:
   ```bash
   git checkout main
   git fetch upstream
   git merge upstream/main
   git checkout -b pdc-7   # atau checkout branch pdc-7 lalu merge upstream/main
   ```
2. Kerjakan **hanya** file di `apps/backend/app/jobs/`. Tabel `jobs` diinisialisasi oleh modul
   jobs sendiri (D-003) — jangan edit `app/models/schema.sql` milik PDC-1.
3. Commit sesering mungkin, pesan diawali `[PDC-7]`.
4. Sebelum membuka PR / mencentang DoD, jalankan app dan test:
   ```bash
   cd apps/backend
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements-dev.txt
   pytest tests/ -v
   uvicorn app.main:app --reload
   ```
5. Push ke fork tim (bukan upstream), buka PR internal ke branch `pdc-7`, lalu setelah
   digabung buka PR akhir ke `drestanto/portfolio-organizer` dengan judul diawali `[PDC-7]` dan
   body minimal `Closes #13` (lihat §3).
6. Tempel bukti DoD (screenshot/GIF/output test) sebagai komentar di Issue #13.
7. Tiap anggota menulis refleksi individu sebagai **komentar terpisah** di Issue #13.

## 3. Model fork & konvensi git

Model yang disetujui dosen: **satu fork tim + collaborators** (detail di `decisions.md` D-001).

- Repo kerja bersama: `https://github.com/muriz-dev/portfolio-organizer` (fork tim).
- Semua anggota sudah diundang sebagai collaborator fork tim.
- Branch integration: `pdc-7` (ada di remote fork).
- Branch protection `pdc-7` dan `main`: **wajib PR + minimal 1 approval**, force-push dan
  deletion dilarang (`enforce_admins: false`, sehingga owner tetap bisa sinkronisasi `main`
  dengan upstream).
- Sub-branch per anggota/tugas: `pdc-7-<nama-tugas>`, mis. `pdc-7-job-manager` (lihat
  `decisions.md` D-012; bentuk `pdc-7/<nama-tugas>` tidak bisa dipakai selama branch `pdc-7` ada).
- Sub-branch di-PR ke `pdc-7` di fork tim untuk review internal; setelah merged semua,
  branch `pdc-7` jadi satu PR akhir ke upstream:
  ```bash
  gh pr create --repo drestanto/portfolio-organizer \
    --base main --head muriz-dev:pdc-7 \
    --title "[PDC-7] Job & Progress Infrastruktur" --body "Closes #13"
  ```
- Commit: `[PDC-7] <ringkasan perubahan>`.
- Update status task di `plan.md`/`progress.md` + baris log koordinasi ikut di PR
  implementasi task yang sama; tidak perlu PR dokumentasi terpisah (D-013). Cukup rujuk
  `PR #N` + commit implementasi (merge SHA opsional).
- `enforce_admins: false` hanya untuk sinkronisasi `main` oleh owner; jalur normal semua
  perubahan ke `pdc-7` tetap PR + approval. Push langsung atau force-push oleh admin bukan
  jalur kerja tim, dan collaborator role `write` tidak bisa melakukannya.
- Sync dengan upstream sebelum membuka/meng-update PR akhir: `git fetch upstream` lalu
  `git merge upstream/main` (atau rebase) di `pdc-7`.
- Bila push ditolak karena upstream berubah: `git fetch upstream` → `git rebase upstream/main`
  → `git push --force-with-lease`.
- Update setelah review dosen: commit baru di `pdc-7` fork tim, push — PR akhir otomatis
  ter-update.

## 4. Pembagian & alur review internal

- **Pembagian**: per komponen — daftar task, pemilik, dan dependency ada di `plan.md`
  (pemetaan pemilik disetujui tim, dapat ditinjau ulang).
- **Koordinator internal**: M. Akbar Al Ghazali ([@GhazaliPHLX](https://github.com/GhazaliPHLX)).
- **Aturan review internal**: setiap PR sub-branch ke `pdc-7` minimal **1 approve dari anggota
  lain (bukan penulis PR)** sebelum di-merge (ditegakkan branch protection).
- **PIC PR akhir ke upstream**: Muhamad Rizki ([@muriz-dev](https://github.com/muriz-dev)) —
  membuka dan memantau PR akhir, memastikan branch `pdc-7` ter-update, body PR `Closes #13`,
  dan bukti DoD sudah ditempel di Issue.

## 5. Koordinasi dengan modul lain

- PDC-7 dipakai oleh semua modul async: **PDC-2** (ingest), **PDC-6** (export PDF), **PDC-8**
  (export package), **PDC-9** (import package). Kontrak API harus stabil dan jelas; koordinasi
  dilakukan dengan keempat modul pemakai.
- Kontrak publik PDC-7 ada di [`module-contract.md`](./module-contract.md).
- Minimal **1 modul lain** (DoD resmi menyebut PDC-2 atau PDC-6) wajib benar-benar memakai
  PDC-7 end-to-end sebagai bukti kontrak.
- **Muhammad Arsya Nurafi** bertanggung jawab:
  - membagikan kontrak PDC-7 ke Issue modul pemakai
    ([PDC-2 #8](https://github.com/drestanto/portfolio-organizer/issues/8),
    [PDC-6 #12](https://github.com/drestanto/portfolio-organizer/issues/12),
    [PDC-8 #14](https://github.com/drestanto/portfolio-organizer/issues/14),
    [PDC-9 #15](https://github.com/drestanto/portfolio-organizer/issues/15)) dan memastikan
    konfirmasi mereka;
  - mencatat PIC/kontak tiap modul pemakai;
  - menjadwalkan dan melakukan cek integrasi end-to-end, lalu mencatat hasilnya di
    `progress.md`.

## 6. Ritme & milestone

Urutan milestone dan exit criteria ada di [`plan.md`](./plan.md) (M0–M6). Tanggal target
milestone internal **dikosongkan** (tidak diisi tim). Tanggal resmi yang dicatat:

- **Deadline resmi:** Rabu, 7 Januari 2027, 23:59 WIB — PR modul, bukti DoD di Issue, dan
  refleksi individu tiap anggota harus sudah masuk.

**Reminder:** lakukan update rutin di group WhatsApp (ringkas, mudah dibaca) dan perbarui
`progress.md`; jangan menunggu deadline untuk mengumpulkan bukti DoD.

## 7. Aturan komunikasi

- Update rutin dan koordinasi harian: **group WhatsApp**, format ringkas agar cepat dan mudah
  dibaca (mis. task ID, status, blocker).
- Update status/blocker → komentar di Issue #13 atau `progress.md`.
- Pertanyaan kontrak → Issue #13, tag dosen/mentor bila perlu.
- Jangan mengandalkan chat pribadi untuk keputusan yang memengaruhi kode.
