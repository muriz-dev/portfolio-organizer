"""PDC-8 — Export Package: bungkus data/ jadi satu file .portfolioorg (SPEC.md §5).

Isi zip: library.db (snapshot), media/... (path relatif), manifest.json.
Format dan fungsi yang dipakai bersama PDC-9 dijelaskan di KONTRAK-PDC9.md.
"""
import hashlib
import json
import multiprocessing
import os
import sqlite3
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from contextlib import closing
from pathlib import Path

CHUNK_SIZE = 1024 * 1024  # 1 MB, supaya video besar tidak dimuat penuh ke memori
DB_NAME = "library.db"
MANIFEST_NAME = "manifest.json"
MIN_FILES_FOR_POOL = 200  # di bawah ini biaya membuat proses lebih mahal dari manfaatnya
FAT32_LIMIT = 4 * 1024**3 - 1


class ExportCancelled(Exception):
    pass


class PackageTooLarge(Exception):
    """Package tidak muat sebagai satu file di drive FAT32."""


class PackageInvalid(Exception):
    """Isi package tidak cocok dengan manifest."""


class _UnreadableFile(Exception):
    def __init__(self, name: str, reason: str):
        self.name, self.reason = name, reason


def _media_files(data_dir: Path) -> list[Path]:
    # Hanya media/: backups/, library.db-wal, dan -shm tidak boleh ikut
    return sorted(p for p in (data_dir / "media").rglob("*") if p.is_file())


def _snapshot_db(db_path: Path, dest: Path) -> None:
    """Salinan database yang konsisten walau mode WAL dan sedang ditulisi."""
    with closing(sqlite3.connect(db_path)) as source, closing(sqlite3.connect(dest)) as target:
        # Export hanya pembaca: aturan single-writer (SPEC §8) tidak dilanggar, dan
        # di mode WAL penulis lain tetap bisa commit selagi snapshot dibuat
        source.execute("PRAGMA query_only=ON")
        source.backup(target)
        # Riwayat job milik komputer ini; jangan bawa job "running" ke komputer lain
        has_jobs = target.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='jobs'"
        ).fetchone()
        if has_jobs:
            target.execute("DELETE FROM jobs")
        target.commit()


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(data_dir: str) -> dict:
    root = Path(data_dir)
    paths = _media_files(root)
    if (root / DB_NAME).is_file():
        paths.insert(0, root / DB_NAME)
    return {"files": [
        {"path": p.relative_to(root).as_posix(), "sha256": _hash_file(p)} for p in paths
    ]}


def _hash_entries(package_path: str, entries: list[dict]) -> list[str]:
    """Dijalankan di proses worker: kembalikan path yang hilang atau hash-nya beda."""
    bad = []
    with zipfile.ZipFile(package_path) as zf:
        for entry in entries:
            digest = hashlib.sha256()
            try:
                with zf.open(entry["path"]) as f:
                    while chunk := f.read(CHUNK_SIZE):
                        digest.update(chunk)
            except (KeyError, OSError, zipfile.BadZipFile):
                bad.append(entry["path"])
                continue
            if digest.hexdigest() != entry["sha256"]:
                bad.append(entry["path"])
    return bad


def verify_package(package_path: str, workers: int | None = None,
                   on_progress=None, should_cancel=None) -> dict:
    """Cek semua sha256 di package secara paralel (data parallelism, process pool).

    Return manifest kalau valid, raise PackageInvalid kalau tidak.
    """
    try:
        with zipfile.ZipFile(package_path) as zf:
            manifest = json.loads(zf.read(MANIFEST_NAME))
        files = manifest["files"]
        names = [e["path"] for e in files]
    except (KeyError, TypeError, ValueError, zipfile.BadZipFile) as exc:
        raise PackageInvalid(f"Package atau manifest rusak: {exc}") from exc

    for name in names:  # tolak path yang bisa keluar dari folder tujuan
        if name.startswith("/") or "\\" in name or ":" in name or ".." in name.split("/"):
            raise PackageInvalid(f"Path tidak aman di manifest: {name}")
    if DB_NAME not in names:
        raise PackageInvalid("library.db tidak ada di manifest")

    workers = workers or min(4, os.cpu_count() or 1)
    size = max(1, len(files) // (workers * 8))
    chunks = [files[i:i + size] for i in range(0, len(files), size)]
    bad, done = [], 0

    def collect(result, count):
        nonlocal done
        if should_cancel and should_cancel():
            raise ExportCancelled()
        bad.extend(result)
        done += count
        if on_progress:
            on_progress(done * 100 // len(files))

    if workers == 1 or len(files) < MIN_FILES_FOR_POOL:
        for chunk in chunks:
            collect(_hash_entries(str(package_path), chunk), len(chunk))
    else:
        # spawn: perilaku sama di Windows, macOS, dan Linux
        pool = ProcessPoolExecutor(workers, mp_context=multiprocessing.get_context("spawn"))
        try:
            futures = {pool.submit(_hash_entries, str(package_path), c): len(c) for c in chunks}
            for future in as_completed(futures):
                collect(future.result(), futures[future])
        finally:
            pool.shutdown(wait=True, cancel_futures=True)

    if bad:
        raise PackageInvalid(f"{len(bad)} file tidak cocok, contoh: {bad[:5]}")
    return manifest


def is_fat32(path: Path) -> bool:
    """Deteksi drive FAT32 (hanya Windows; OS lain dianggap bukan)."""
    if os.name != "nt":
        return False
    import ctypes
    name = ctypes.create_unicode_buffer(32)
    ok = ctypes.windll.kernel32.GetVolumeInformationW(
        path.anchor, None, 0, None, None, None, name, len(name))
    return bool(ok) and name.value.upper() == "FAT32"


def _write_zip(partial: Path, entries: list, on_progress, check_cancel) -> None:
    manifest = {"files": []}
    total, last_percent = len(entries), -1
    # ZIP_STORED: foto/video sudah terkompresi, jadi tidak perlu dikompres lagi
    with zipfile.ZipFile(partial, "w", zipfile.ZIP_STORED) as zf:
        for index, (source, name) in enumerate(entries, start=1):
            check_cancel()
            digest = hashlib.sha256()
            try:
                info = zipfile.ZipInfo.from_file(source, name, strict_timestamps=False)
                src = source.open("rb")
            except OSError as exc:
                raise _UnreadableFile(name, str(exc)) from exc
            # Hash dihitung dari byte yang sama dengan yang masuk zip
            with src, zf.open(info, "w", force_zip64=True) as dst:
                while True:
                    check_cancel()
                    try:
                        chunk = src.read(CHUNK_SIZE)
                    except OSError as exc:
                        raise _UnreadableFile(name, str(exc)) from exc
                    if not chunk:
                        break
                    digest.update(chunk)
                    dst.write(chunk)
            manifest["files"].append({"path": name, "sha256": digest.hexdigest()})

            percent = index * 90 // total  # 90-99 dipakai verifikasi
            if on_progress and percent != last_percent:
                on_progress(percent)
                last_percent = percent
        zf.writestr(MANIFEST_NAME, json.dumps(manifest, indent=2))


def build_package(data_dir: str, output_path: str, on_progress=None,
                  should_cancel=None, workers: int | None = None) -> dict:
    root = Path(data_dir).resolve()
    output = Path(output_path).resolve()
    db_path = root / DB_NAME

    if not db_path.is_file():
        raise FileNotFoundError(f"Database tidak ditemukan: {db_path}")
    if output.is_relative_to(root):
        raise ValueError("File export tidak boleh disimpan di dalam folder data/")

    output.parent.mkdir(parents=True, exist_ok=True)

    def check_cancel():
        if should_cancel and should_cancel():
            raise ExportCancelled()

    errors = []
    # Semua ditulis ke folder sementara dulu; kalau gagal/cancel otomatis terhapus
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".export-") as tmp:
        snapshot = Path(tmp) / DB_NAME
        _snapshot_db(db_path, snapshot)

        entries = [(snapshot, DB_NAME)]
        entries += [(p, p.relative_to(root).as_posix()) for p in _media_files(root)]
        partial = Path(tmp) / "package.part"

        # Cek SEBELUM menulis. Isi zip tidak dikompres, jadi ukurannya minimal sebesar isinya
        if is_fat32(output):
            total_bytes = sum(source.stat().st_size for source, _ in entries)
            if total_bytes > FAT32_LIMIT:
                raise PackageTooLarge(
                    "Drive tujuan FAT32 (batas 4GB per file). "
                    "Pilih drive lain dengan format exFAT atau NTFS.")

        while True:
            try:
                _write_zip(partial, entries, on_progress, check_cancel)
                break
            except _UnreadableFile as bad:
                if bad.name == DB_NAME:
                    raise OSError(bad.reason) from bad
                errors.append({"code": "MEDIA_UNREADABLE",
                               "message": "File tidak bisa dibaca, dilewati",
                               "details": {"file": bad.name, "reason": bad.reason}})
                # Ulangi tanpa file itu supaya zip tidak berisi potongan file
                entries = [e for e in entries if e[1] != bad.name]

        report = None
        if on_progress:
            report = lambda percent: on_progress(90 + percent * 9 // 100)
        verify_package(str(partial), workers, report, should_cancel)

        check_cancel()
        os.replace(partial, output)  # file final hanya muncul kalau sudah lengkap

    size = output.stat().st_size
    warnings = []
    if is_fat32(output):
        warnings.append("Drive tujuan FAT32: batas 4GB per file.")
    elif size > FAT32_LIMIT:
        warnings.append("Package di atas 4GB, tidak bisa disalin ke drive FAT32.")
    return {"path": str(output), "file_count": len(entries), "size_bytes": size,
            "errors": errors, "warnings": warnings}
