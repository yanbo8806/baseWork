"""Export only the new AI Studio files; preserve unrelated source patches and staging."""
from pathlib import Path
import subprocess
import tempfile
import shutil
ROOT=Path(__file__).resolve().parents[1]
groups={
 'backend':('app/yudao',[
 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioController.java',
 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioService.java',
 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioSso.java',
 'yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioTools.java',
 'yudao-server/src/test/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioSsoTest.java']),
 'frontend':('app/yudao-ui-admin-vue3',['src/api/work/ai-studio.ts','src/views/work/ai-studio/index.vue'])}
for name,(checkout,paths) in groups.items():
    with tempfile.TemporaryDirectory(prefix='maxkb-source-') as temporary:
        folder=Path(temporary)
        subprocess.run(['git','init','-q'],cwd=folder,check=True)
        for relative in paths:
            target=folder/relative;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(ROOT/checkout/relative,target)
        subprocess.run(['git','add','-A'],cwd=folder,check=True,capture_output=True)
        patch=subprocess.check_output(['git','diff','--cached','--binary'],cwd=folder)
        (ROOT/f'patches/maxkb-{name}.patch').write_bytes(patch)
        for relative in paths:(folder/relative).unlink()
        subprocess.run(['git','apply',str(ROOT/f'patches/maxkb-{name}.patch')],cwd=folder,check=True)
        for relative in paths:
            assert (folder/relative).read_bytes().replace(b'\r\n',b'\n')==(ROOT/checkout/relative).read_bytes().replace(b'\r\n',b'\n')
        print(name,len(paths),'files reproduced exactly')
