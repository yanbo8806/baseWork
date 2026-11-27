"""Verify task patches after the saved platform patches, without touching either checkout."""
import json
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
lock = json.loads((root / 'upstream-lock.json').read_text('utf8'))
paths = {
    'frontend': ['src/router/modules/remaining.ts', 'src/views/report/examples/index.vue', 'src/config/axios/service.ts'],
    'backend': [],
}
for key, existing in paths.items():
    source = root / lock[key]['path']
    with tempfile.TemporaryDirectory(prefix='screen-replay-', dir=root / '.runtime/telecom-screen') as temporary:
        target = Path(temporary).resolve()
        assert target.is_relative_to((root / '.runtime/telecom-screen').resolve())
        for path in existing:
            content = subprocess.run(['git', 'show', lock[key]['commit'] + ':' + path], cwd=source, capture_output=True)
            if content.returncode == 0:
                file = target / path; file.parent.mkdir(parents=True, exist_ok=True); file.write_bytes(content.stdout)
        if existing:
            subprocess.run(['git', 'apply', *['--include=' + path for path in existing], str(root / lock[key]['patch'])], cwd=target, check=True, capture_output=True)
        patch = root / 'patches' / ('telecom-screen-' + key + '.patch')
        subprocess.run(['git', 'apply', '--check', str(patch)], cwd=target, check=True, capture_output=True)
        subprocess.run(['git', 'apply', str(patch)], cwd=target, check=True, capture_output=True)
        subprocess.run(['git', 'apply', '--reverse', '--check', str(patch)], cwd=target, check=True, capture_output=True)
        print(key + ': task patch replays after saved platform source, with a reversible result')
