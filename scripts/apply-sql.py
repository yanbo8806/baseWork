"""Run a local project SQL migration through this project's Docker MySQL service."""
from pathlib import Path
import argparse
import subprocess

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("file")
args = parser.parse_args()
path = (ROOT / args.file).resolve()
if not path.is_relative_to(ROOT) or path.suffix != ".sql":
    raise SystemExit("SQL must be a .sql file inside the project")
command = ["docker", "compose", "--env-file", "deploy/.env", "-f", "deploy/compose.yaml",
           "exec", "-T", "mysql", "sh", "-c",
           'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -uroot "$MYSQL_DATABASE"']
result = subprocess.run(command, input=path.read_bytes(), cwd=ROOT, capture_output=True)
if result.returncode:
    print(result.stderr.decode("utf-8", errors="replace"))
    raise SystemExit(result.returncode)
print("Applied", path.relative_to(ROOT))
