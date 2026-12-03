"""Read-only SQLite inventory and synthetic ABI smoke; never installs a package."""
import hashlib
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile


def probe():
    with tempfile.TemporaryDirectory(prefix="aptron-sqlite-qualification-") as root:
        db = Path(root) / "synthetic.db"
        with closing(sqlite3.connect(db)) as connection:
            source_id = connection.execute("SELECT sqlite_source_id()").fetchone()[0]
            options = sorted(row[0] for row in connection.execute("PRAGMA compile_options"))
            journal = connection.execute("PRAGMA journal_mode=WAL").fetchone()[0]
            connection.execute("PRAGMA synchronous=FULL")
            if journal.lower() != "wal" or connection.execute("PRAGMA synchronous").fetchone()[0] != 2:
                raise ValueError("Synthetic WAL FULL contract failed")
            connection.execute("CREATE TABLE events (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)")
            connection.execute("INSERT INTO events VALUES (1, 'synthetic')")
            connection.commit()
            connection.execute("INSERT INTO events VALUES (2, 'rollback')")
            connection.rollback()
            connection.execute("CREATE VIRTUAL TABLE search USING fts5(body)")
            connection.execute("INSERT INTO search VALUES ('synthetic marker')")
            if connection.execute("SELECT count(*) FROM search WHERE search MATCH 'marker'").fetchone() != (1,):
                raise ValueError("Synthetic FTS5 contract failed")
            connection.commit()
        with closing(sqlite3.connect(db)) as reopened:
            if reopened.execute("SELECT id, payload FROM events").fetchall() != [(1, "synthetic")]:
                raise ValueError("Synthetic commit/reopen contract failed")
            if reopened.execute("PRAGMA integrity_check").fetchone() != ("ok",):
                raise ValueError("Synthetic integrity check failed")
    # Observe the library mapped by Python, not just a separately installed CLI.
    maps = Path("/proc/self/maps")
    libraries = {}
    if maps.is_file():
        for line in maps.read_text().splitlines():
            fields = line.split(maxsplit=5)
            if len(fields) == 6:
                path = Path(fields[5])
                if path.is_absolute() and path.name.startswith("libsqlite3.so") and path.is_file():
                    with path.open("rb") as stream:
                        libraries[str(path)] = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"schema": 1, "status": "SYNTHETIC_SMOKE_ONLY", "sqlite_version": sqlite3.sqlite_version,
            "sqlite_source_id": source_id, "compile_options": options, "mapped_libraries": libraries,
            "wal_full_smoke": True, "fts5_smoke": True, "commit_reopen_smoke": True,
            "package_provenance_verified": False, "session_extension_qualified": False,
            "four_cves_remediated": False, "release_eligible": False}


if __name__ == "__main__":
    print(json.dumps(probe(), indent=2))
