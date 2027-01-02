# Kontrak PDC-8 (export) untuk PDC-9 (import)

Status: usulan PDC-8, belum disepakati PDC-9.

## Isi file `.portfolioorg` (zip, tanpa kompresi, ZIP64)

- `manifest.json`: `{"files": [{"path": "library.db", "sha256": "..."}, ...]}`
- `library.db`: snapshot lewat SQLite backup API. Tabel `jobs` dikosongkan.
- `media/...`: path relatif terhadap `data/`, selalu memakai `/`.

`manifest.json` tidak tercantum di daftar `files`. Folder `backups/` tidak ikut.

## Fungsi yang boleh langsung dipakai

```python
from app.transfer.export_package import verify_package, PackageInvalid

manifest = verify_package(package_path)  # raise PackageInvalid kalau tidak cocok
```

Argumen opsional: `workers`, `on_progress(0..100)`, `should_cancel()`.
Saat cancel, fungsi ini raise `ExportCancelled`.

## Alur import yang disarankan

1. `verify_package(package_path)`.
2. Ekstrak **hanya** file yang ada di `manifest["files"]` ke folder staging.
3. Cek ulang hash hasil ekstrak, lalu swap atomik dengan `data/`.
4. Kalau gagal di langkah mana pun, `data/` lama tidak disentuh.

## Riwayat job saat import

Tabel `jobs` dikosongkan dari snapshot. PDC-9 mempertahankan job import yang sedang jalan dengan
`export_job()` sebelum swap dan `restore_job()` sesudahnya (PDC-7, D-014).
