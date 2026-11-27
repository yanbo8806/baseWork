"""Export and verify complete Work sources against the pinned public upstreams."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def export():
    upstreams = json.loads((ROOT / 'upstream-lock.json').read_text('utf-8'))
    manifest = {'format': 1, 'kind': 'complete-worktree-patches', 'repositories': {}}
    destination = ROOT / 'patches/public'
    destination.mkdir(parents=True, exist_ok=True)
    notices = ROOT / 'third-party/licenses'
    notices.mkdir(parents=True, exist_ok=True)
    for name, source in upstreams.items():
        checkout = ROOT / source['path']
        with tempfile.TemporaryDirectory(prefix='work-public-source-') as directory:
            env = {**os.environ, 'GIT_INDEX_FILE': str(Path(directory) / 'index')}
            def git(*args):
                return subprocess.check_output(['git', *args], cwd=checkout, env=env, stderr=subprocess.PIPE)
            git('read-tree', 'HEAD')
            git('add', '-A', '--', '.')
            tree = git('write-tree').decode().strip()
            patch = destination / (name + '-work.patch')
            patch.write_bytes(git('diff', '--cached', '--binary', '--no-ext-diff', source['commit']))
            # Reconstruct in a disposable index; never alter an application's real index or files.
            git('read-tree', source['commit'])
            git('apply', '--cached', '--check', str(patch))
            git('apply', '--cached', str(patch))
            if git('write-tree').decode().strip() != tree:
                raise RuntimeError('Source reconstruction mismatch: ' + name)
            original_license = git('show', source['commit'] + ':LICENSE')
        (notices / (name + '-LICENSE')).write_bytes(original_license)
        manifest['repositories'][name] = {
            'path': source['path'], 'url': source['url'], 'commit': source['commit'],
            'patch': patch.relative_to(ROOT).as_posix(),
            'sha256': hashlib.sha256(patch.read_bytes()).hexdigest(), 'tree': tree,
        }
        print('PASS', name, 'complete source reconstructed;', patch.stat().st_size, 'patch bytes')
    (ROOT / 'public-source-lock.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', 'utf-8')


if __name__ == '__main__':
    export()
