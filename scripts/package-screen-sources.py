"""Create task-only source patches without staging or committing the user's repositories."""
from pathlib import Path
import argparse
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
baseline = root / '.runtime/telecom-screen/baseline'
frontend = root / 'app/yudao-ui-admin-vue3'
backend = root / 'app/yudao'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--target', choices=['frontend', 'backend'], help='Only refresh this patch layer')
args = parser.parse_args()
if (root/'patches/safety-screen-frontend.patch').is_file():
    raise RuntimeError('Safety products are a later source layer. Use package-safety-sources.py for their edits; do not fold them into the older telecom patch.')
tasks = [
    ('frontend', frontend, {
        'src/router/modules/remaining.ts': baseline/'remaining.ts',
        'src/views/report/examples/index.vue': baseline/'examples.vue',
        'src/config/axios/service.ts': baseline/'axios-service.ts',
    }, ['src/components/ScreenChrome', 'src/views/report/telecom', 'src/views/screen/instances', 'src/api/work/screens.ts', 'public/telecom-screen']),
    ('backend', backend, {}, [
        'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenInstanceController.java',
        'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenInstanceService.java',
        'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenTelecomDataStore.java',
        'yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenAccess.java',
        'yudao-server/src/test/java/cn/iocoder/yudao/server/work/WorkScreenInstanceServiceTest.java',
        'yudao-server/src/test/java/cn/iocoder/yudao/server/work/WorkScreenAccessTest.java',
    ]),
]
for name, source, existing, additions in tasks:
    if args.target and name != args.target:
        continue
    with tempfile.TemporaryDirectory(prefix='screen-patch-', dir=root/'.runtime/telecom-screen') as temporary:
        folder=Path(temporary).resolve()
        if not folder.is_relative_to((root/'.runtime/telecom-screen').resolve()):
            raise RuntimeError('Invalid temporary package target')
        before, after = folder/'before', folder/'after'
        before.mkdir(); after.mkdir()
        files=set(existing)
        for relative in additions:
            target=source/relative
            if target.is_file(): files.add(relative)
            else: files.update(str(file.relative_to(source)).replace('\\','/') for file in target.rglob('*') if file.is_file())
        for relative in sorted(files):
            if relative in existing:
                if not existing[relative].is_file(): raise RuntimeError('Missing pre-task baseline: '+relative)
                (before/relative).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(existing[relative], before/relative)
            (after/relative).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source/relative, after/relative)
        # The next delivery layer changes this screen-management file. Strip only that layer
        # in the temporary copy so refreshing this patch cannot double-apply edition edits.
        layered = 'src/views/screen/instances/index.vue'
        edition_patch = root/'patches/deployment-frontend.patch'
        if name == 'frontend' and edition_patch.is_file():
            checked = subprocess.run(['git','apply','--reverse','--check','--include='+layered,str(edition_patch)],cwd=after,capture_output=True)
            if checked.returncode == 0:
                subprocess.run(['git','apply','--reverse','--include='+layered,str(edition_patch)],cwd=after,check=True,capture_output=True)
            else:
                unapplied = subprocess.run(['git','apply','--check','--include='+layered,str(edition_patch)],cwd=after,capture_output=True)
                if unapplied.returncode: raise RuntimeError('Cannot separate screen and deployment edits; preserve both patches and resolve their layering')
        result=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--binary','--src-prefix=a/','--dst-prefix=b/','before','after'],cwd=folder,capture_output=True)
        if result.returncode not in (0,1): raise RuntimeError(result.stderr.decode('utf8',errors='replace'))
        patch=result.stdout.replace(b'a/before/',b'a/').replace(b'b/after/',b'b/').replace(b'a/after/',b'a/').replace(b'b/before/',b'b/')
        destination=root/'patches'/('telecom-screen-'+name+'.patch')
        destination.write_bytes(patch)
        check=subprocess.run(['git','apply','--reverse','--check',str(destination)],cwd=after,capture_output=True)
        if check.returncode: raise RuntimeError(check.stderr.decode('utf8',errors='replace'))
        print(name, ': task-only patch verified against its isolated source layer;', len(files), 'files')
