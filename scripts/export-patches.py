"""Capture reviewed source changes relative to fixed public upstream commits."""
from pathlib import Path
import json
import subprocess

root = Path(__file__).resolve().parents[1]
lock = json.loads((root / "upstream-lock.json").read_text("utf-8"))
(root / "patches").mkdir(exist_ok=True)
for repository in lock.values():
    result = subprocess.run(["git", "diff", "--binary", repository["commit"], "HEAD"],
                            cwd=root / repository["path"], capture_output=True, check=True)
    (root / repository["patch"]).write_bytes(result.stdout)
    print("Exported", repository["patch"])
