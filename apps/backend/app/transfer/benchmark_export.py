"""Benchmark verifikasi package dengan 1, 2, 4 worker.

Jalankan dari apps/backend:  python -m app.transfer.benchmark_export
"""
import os
import sqlite3
import tempfile
import time
from contextlib import closing
from pathlib import Path

from app.transfer.export_package import build_package, verify_package

FILES, SIZE = 2000, 512 * 1024  # total sekitar 1 GB


def main():
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "data"
        (data / "media" / "originals").mkdir(parents=True)
        block = os.urandom(SIZE)
        for i in range(FILES):
            (data / "media" / "originals" / f"f{i}.bin").write_bytes(block)
        with closing(sqlite3.connect(data / "library.db")) as conn:
            conn.execute("CREATE TABLE t (x)")
        package = str(Path(tmp) / "bench.portfolioorg")
        build_package(str(data), package)
        verify_package(package, workers=1)  # pemanasan cache disk

        base = None
        print(f"CPU: {os.cpu_count()} | {FILES} file x {SIZE // 1024} KB")
        for workers in (1, 2, 4):
            times = []
            for _ in range(3):
                start = time.perf_counter()
                verify_package(package, workers=workers)
                times.append(time.perf_counter() - start)
            best = min(times)
            base = base or best
            print(f"{workers} worker: {best:.2f} detik, speedup {base / best:.2f}x")


if __name__ == "__main__":
    main()
