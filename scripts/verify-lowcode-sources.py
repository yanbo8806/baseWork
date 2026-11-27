"""Rebuild only the files touched here from pinned upstream and the ordered patch layers."""
from pathlib import Path
import json
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]
lock=json.loads((ROOT/'upstream-lock.json').read_text(encoding='utf-8'))
targets={
    'backend':['yudao-server/src/main/java/cn/iocoder/yudao/server/work/forms/'+n+'.java' for n in ('WorkFormSchema','WorkFormBpm','WorkFormService','WorkFormController','WorkFormExperience')],
    'frontend':['src/permission.ts','src/router/modules/remaining.ts','src/api/work/forms.ts','src/views/work/forms/index.vue','src/views/work/forms/public.vue','src/views/work/forms/templates.ts','src/views/work/forms/ExperienceRenderer.vue','src/views/work/forms/FormLogic.vue','src/views/work/forms/ResultBoard.vue','src/views/work/forms/gallery.json']
}
for kind,paths in targets.items():
    repository=lock[kind];checkout=ROOT/repository['path']
    with tempfile.TemporaryDirectory(prefix='verify-work-lowcode-') as temporary:
        folder=Path(temporary);subprocess.run(['git','init','-q'],cwd=folder,check=True)
        for path in paths:
            original=subprocess.run(['git','show',repository['commit']+':'+path],cwd=checkout,capture_output=True)
            if original.returncode==0:
                destination=folder/path;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(original.stdout)
        layers=[repository['patch']]+['patches/'+name+'-'+kind+'.patch' for name in ('telecom-screen','deployment','safety-screen','government-screen','pipe-erp','maxkb','lowcode')]
        for layer in layers:
            patch=ROOT/layer
            if not patch.exists():continue
            text=patch.read_text(encoding='utf-8')
            matches=[path for path in paths if 'diff --git a/'+path+' b/'+path in text]
            if matches:
                # A full primary patch may already contain an isolated layer.
                args=['git','apply',*['--include='+path for path in matches]]
                applied=subprocess.run(args+['--reverse','--check',str(patch)],cwd=folder,capture_output=True)
                if applied.returncode!=0:subprocess.run(args+[str(patch)],cwd=folder,check=True,capture_output=True)
        for path in paths:
            assert (folder/path).read_bytes().replace(b'\r\n',b'\n')==(checkout/path).read_bytes().replace(b'\r\n',b'\n'),path
    print('PASS',kind,len(paths),'files reconstructed from pinned source and ordered delivery patches')
