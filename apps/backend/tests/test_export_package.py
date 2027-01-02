import hashlib
import json
import sqlite3
import threading
import zipfile
from contextlib import closing

import pytest

from app.transfer import export_package, router
from app.transfer.export_package import (ExportCancelled, PackageInvalid, build_package,
                                         verify_package)


@pytest.fixture
def data_dir(tmp_path):
    root = tmp_path / "data"
    (root / "media" / "originals" / "ab").mkdir(parents=True)
    (root / "backups").mkdir()
    (root / "backups" / "lama.db").write_bytes(b"x")
    for i in range(20):
        (root / "media" / "originals" / "ab" / f"foto_{i}.jpg").write_bytes(f"isi {i}".encode())
    with closing(sqlite3.connect(root / "library.db")) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("CREATE TABLE activities (title TEXT)")
        conn.execute("INSERT INTO activities VALUES ('Training')")
        conn.commit()
    return root


def test_manifest_cocok_dengan_isi(data_dir, tmp_path):
    out = tmp_path / "hasil.portfolioorg"
    progress = []
    result = build_package(str(data_dir), str(out), on_progress=progress.append)

    with zipfile.ZipFile(out) as zf:
        manifest = json.loads(zf.read("manifest.json"))
        listed = {e["path"] for e in manifest["files"]}
        assert listed == set(zf.namelist()) - {"manifest.json"}
        for entry in manifest["files"]:
            assert hashlib.sha256(zf.read(entry["path"])).hexdigest() == entry["sha256"]
        zf.extractall(tmp_path / "komputer_lain")

    assert result["file_count"] == 21
    assert not any(name.startswith("backups") for name in listed)
    assert progress == sorted(progress) and progress[-1] >= 90 and max(progress) <= 99
    with closing(sqlite3.connect(tmp_path / "komputer_lain" / "library.db")) as conn:
        assert conn.execute("SELECT title FROM activities").fetchone()[0] == "Training"


def test_cancel_tidak_menyisakan_file(data_dir, tmp_path):
    out_dir = tmp_path / "out"
    with pytest.raises(ExportCancelled):
        build_package(str(data_dir), str(out_dir / "a.portfolioorg"), should_cancel=lambda: True)
    assert list(out_dir.iterdir()) == []


def test_tolak_output_di_dalam_data(data_dir):
    with pytest.raises(ValueError):
        build_package(str(data_dir), str(data_dir / "a.portfolioorg"))


def test_file_tidak_terbaca_dilewati(data_dir, tmp_path, monkeypatch):
    rusak = data_dir / "media" / "originals" / "ab" / "foto_3.jpg"
    asli = export_package.Path.open

    def buka(self, *args, **kwargs):
        if self == rusak.resolve():
            raise PermissionError("dikunci")
        return asli(self, *args, **kwargs)

    monkeypatch.setattr(export_package.Path, "open", buka)
    result = build_package(str(data_dir), str(tmp_path / "a.portfolioorg"))
    assert result["file_count"] == 20
    assert result["errors"][0]["details"]["file"] == "media/originals/ab/foto_3.jpg"


def test_verifikasi_paralel(data_dir, tmp_path, monkeypatch):
    monkeypatch.setattr(export_package, "MIN_FILES_FOR_POOL", 1)
    out = tmp_path / "a.portfolioorg"
    build_package(str(data_dir), str(out), workers=2)
    assert len(verify_package(str(out), workers=2)["files"]) == 21


def test_package_diubah_ditolak(data_dir, tmp_path):
    out = tmp_path / "a.portfolioorg"
    build_package(str(data_dir), str(out))
    rusak = tmp_path / "rusak.portfolioorg"
    with zipfile.ZipFile(out) as src, zipfile.ZipFile(rusak, "w") as dst:
        for name in src.namelist():
            dst.writestr(name, b"diubah" if name.endswith("foto_1.jpg") else src.read(name))
    with pytest.raises(PackageInvalid):
        verify_package(str(rusak))


@pytest.mark.parametrize("batal,status", [(False, "completed"), (True, "cancelled")])
def test_status_job(data_dir, tmp_path, monkeypatch, batal, status):
    catatan = []
    monkeypatch.setattr(router.db, "DATA_DIR", data_dir)
    monkeypatch.setattr(router.manager, "update_progress", lambda *a: None)
    monkeypatch.setattr(router.manager, "is_cancel_requested", lambda job_id: batal)
    for nama in ("completed", "cancelled", "failed"):
        monkeypatch.setattr(router.manager, f"mark_{nama}",
                            lambda *a, n=nama: catatan.append(n), raising=False)
    router._run_export("job", str(tmp_path / "out" / "a.portfolioorg"))
    assert catatan == [status]


def test_export_selagi_database_ditulisi(data_dir, tmp_path):
    berhenti, mulai, galat = threading.Event(), threading.Event(), []

    def penulis():
        try:
            with closing(sqlite3.connect(data_dir / "library.db")) as conn:
                while not berhenti.is_set():
                    conn.execute("INSERT INTO activities VALUES ('baru')")
                    conn.commit()
                    mulai.set()
        except Exception as exc:
            galat.append(exc)
            mulai.set()

    thread = threading.Thread(target=penulis)
    thread.start()
    mulai.wait(5)
    try:
        out = tmp_path / "a.portfolioorg"
        build_package(str(data_dir), str(out))
    finally:
        berhenti.set()
        thread.join()

    assert galat == []
    with zipfile.ZipFile(out) as zf:
        zf.extract("library.db", tmp_path / "hasil")
    for db_file in (tmp_path / "hasil" / "library.db", data_dir / "library.db"):
        with closing(sqlite3.connect(db_file)) as conn:
            assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"


def test_fat32_ditolak_sebelum_menulis(data_dir, tmp_path, monkeypatch):
    monkeypatch.setattr(export_package, "is_fat32", lambda path: True)
    monkeypatch.setattr(export_package, "FAT32_LIMIT", 10)
    out_dir = tmp_path / "out"
    with pytest.raises(export_package.PackageTooLarge):
        build_package(str(data_dir), str(out_dir / "a.portfolioorg"))
    assert list(out_dir.iterdir()) == []
