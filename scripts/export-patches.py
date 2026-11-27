"""Capture reviewed source changes relative to fixed public upstream commits."""
from pathlib import Path
import argparse, json, os, tempfile
import subprocess

root = Path(__file__).resolve().parents[1]
lock = json.loads((root / "upstream-lock.json").read_text("utf-8"))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--only', nargs='+', choices=lock.keys(), help='Export only the selected source repositories')
selected = parser.parse_args().only
(root / "patches").mkdir(exist_ok=True)
for name, repository in lock.items():
    if selected and name not in selected:
        continue
    # A disposable index includes reviewed work-in-progress and new source files without staging
    # or committing anything in the user's real checkout. Ignored runtime secrets stay excluded.
    with tempfile.TemporaryDirectory(prefix="work-patch-") as directory:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(directory) / "index")}
        options = {"cwd": root / repository["path"], "capture_output": True, "check": True, "env": env}
        subprocess.run(["git", "read-tree", "HEAD"], **options)
        subprocess.run(["git", "add", "-A", "--", "."], **options)
        result = subprocess.run(["git", "diff", "--cached", "--binary", repository["commit"]], **options)
    (root / repository["patch"]).write_bytes(result.stdout)
    print("Exported", repository["patch"])
