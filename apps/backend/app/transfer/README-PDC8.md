# PDC-8 Export Package

`POST /transfer/export` (body `{}` atau `{"output_path": "..."}`) membalas `202 {"job_id"}`.
Pantau lewat `GET /jobs/{job_id}`. Butuh modul job PDC-7.

Hasil job: `path`, `file_count`, `size_bytes`, `errors` (file yang dilewati), `warnings` (FAT32).

## Teknik PDC

- **Data parallelism:** setelah zip ditulis, semua sha256 diverifikasi dengan process pool
  (maksimal 4 worker). Penulisan zip tetap berurutan karena satu file zip hanya punya satu
  penulis, dan hash manifest dihitung dari byte yang benar-benar ditulis.
- **Single machine, bukan distributed:** aplikasi ini offline di satu laptop tanpa server
  hosted. Sumber dan tujuan ada di disk yang sama, jadi tidak ada mesin lain untuk
  dikoordinasikan.
- **SQLite WAL:** database dibaca lewat backup API sehingga snapshot konsisten walau
  proses lain sedang menulis. Export tidak menulis ke database sumber (`query_only`),
  jadi aturan single-writer terjaga. Status job ditulis oleh modul PDC-7.
- **FTS5:** tidak relevan untuk modul ini karena export tidak melakukan pencarian.

## Tes dan benchmark

```
python -m pytest tests -v
python -m app.transfer.benchmark_export
```

## Batasan

Verifikasi membaca ulang seluruh package, jadi export lebih lama dengan imbalan hasil
yang sudah terbukti cocok. File media yang berubah setelah database di-snapshot bisa
tidak sinkron dengan database.
