"""Apply immutable project migrations once; never re-seed or overwrite an existing installation."""
from pathlib import Path
import hashlib
import subprocess

ROOT = Path(__file__).resolve().parents[1]
COMMAND = ["docker", "compose", "--env-file", "deploy/.env", "-f", "deploy/compose.yaml",
           "exec", "-T", "mysql", "sh", "-c",
           'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -N -B -uroot "$MYSQL_DATABASE"']


def sql(source: bytes) -> str:
    result = subprocess.run(COMMAND, input=source, cwd=ROOT, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace"))
    return result.stdout.decode("utf-8", errors="replace")


sql(b"CREATE TABLE IF NOT EXISTS work_schema_migration (name VARCHAR(160) PRIMARY KEY, checksum CHAR(64) NOT NULL, applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB;")
for migration in sorted((ROOT / "deploy/mysql").glob("*.sql")):
    content = migration.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    existing = sql(f"SELECT checksum FROM work_schema_migration WHERE name='{migration.name}';".encode()).strip()
    if existing:
        if existing != digest:
            raise RuntimeError(f"Migration {migration.name} changed after application. Add a new migration instead.")
        print("Unchanged", migration.name, flush=True)
        continue
    sql(content)
    sql(f"INSERT INTO work_schema_migration (name,checksum) VALUES ('{migration.name}','{digest}');".encode())
    print("Applied", migration.name, flush=True)
