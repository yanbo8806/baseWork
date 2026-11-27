"""Export only low-code files and the two public-route edits; verify exact reproduction."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
groups = {
    'backend': ('app/yudao', [
        'yudao-server/src/main/java/cn/iocoder/yudao/server/work/forms/' + name + '.java'
        for name in ('WorkFormSchema', 'WorkFormBpm', 'WorkFormService', 'WorkFormController','WorkFormExperience')
    ], {}),
    'frontend': ('app/yudao-ui-admin-vue3', [
        'src/api/work/forms.ts', 'src/views/work/forms/templates.ts',
        'src/views/work/forms/index.vue', 'src/views/work/forms/public.vue',
        'src/views/work/forms/ExperienceRenderer.vue','src/views/work/forms/FormLogic.vue','src/views/work/forms/ResultBoard.vue','src/views/work/forms/gallery.json'
    ], {'src/permission.ts': 'permission.ts', 'src/router/modules/remaining.ts': 'remaining.ts'})
}

for name, (checkout, added, shared) in groups.items():
    patch_path = ROOT / f'patches/lowcode-{name}.patch'
    with tempfile.TemporaryDirectory(prefix='work-lowcode-source-') as temporary:
        folder = Path(temporary)
        subprocess.run(['git', 'init', '-q'], cwd=folder, check=True)
        baselines = {}
        for relative, filename in shared.items():
            target = folder / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            snapshot = ROOT / '.runtime/lowcode-baseline' / filename
            if snapshot.exists():
                baselines[relative] = snapshot.read_bytes()
            else:
                # Recover the prior baseline from the existing isolated patch.
                # Fail on conflicts instead of folding unrelated edits into it.
                if not patch_path.exists():
                    raise RuntimeError('Missing initial baseline for ' + relative)
                shutil.copy2(ROOT / checkout / relative, target)
                subprocess.run(['git', 'apply', '--reverse', '--include=' + relative, str(patch_path)], cwd=folder, check=True)
                baselines[relative] = target.read_bytes()
            target.write_bytes(baselines[relative])
        if shared:
            subprocess.run(['git', 'add', '.'], cwd=folder, check=True, capture_output=True)
        for relative in added + list(shared):
            target = folder / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / checkout / relative, target)
        subprocess.run(['git', 'add', '-N', '.'], cwd=folder, check=True, capture_output=True)
        patch_path.write_bytes(subprocess.check_output(['git', 'diff', '--binary'], cwd=folder))
        for relative in added:
            (folder / relative).unlink()
        for relative, data in baselines.items():
            (folder / relative).write_bytes(data)
        subprocess.run(['git', 'apply', '--check', str(patch_path)], cwd=folder, check=True)
        subprocess.run(['git', 'apply', str(patch_path)], cwd=folder, check=True)
        for relative in added + list(shared):
            assert (folder / relative).read_bytes().replace(b'\r\n', b'\n') == (ROOT / checkout / relative).read_bytes().replace(b'\r\n', b'\n'), relative
        print(name, len(added), 'new files and', len(shared), 'targeted edits reproduced exactly')
