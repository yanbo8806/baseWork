"""Package only scoped pipe sources and explicitly captured shared frontend changes."""
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / '.runtime/pipe-erp/baseline'
SHARED = ['src/router/index.ts', 'src/permission.ts', 'src/config/axios/service.ts', 'src/views/mes/dv/machinery/MachineryForm.vue', 'src/views/oa/file/index.vue', 'src/views/oa/file/OaFilePreview.vue']
TASKS = [
    ('backend', 'app/yudao', ['yudao-server/src/main/java/cn/iocoder/yudao/server/work/pipe', 'yudao-server/src/test/java/cn/iocoder/yudao/server/work/pipe']),
    ('frontend', 'app/yudao-ui-admin-vue3', ['src/views/pipe', 'src/api/work/pipe.ts']),
]
for name, checkout, additions in TASKS:
    source = ROOT / checkout
    with tempfile.TemporaryDirectory(prefix='pipe-package-', dir=ROOT/'.runtime/pipe-erp') as temporary:
        folder = Path(temporary).resolve()
        assert folder.is_relative_to((ROOT/'.runtime/pipe-erp').resolve())
        before, after = folder/'before', folder/'after'
        before.mkdir(); after.mkdir()
        files = set()
        for item in additions:
            path = source/item
            if path.is_file(): files.add(item)
            elif path.is_dir(): files.update(p.relative_to(source).as_posix() for p in path.rglob('*') if p.is_file())
            else: raise RuntimeError('Missing pipe source: '+item)
        if name == 'frontend':
            for item in SHARED:
                baseline = BASE/item
                if not baseline.is_file(): raise RuntimeError('Missing captured baseline: '+item)
                target = before/item; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(baseline,target)
                files.add(item)
        if name == 'backend':
            item='yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkStandaloneInitializer.java'
            current=(source/item).read_text('utf8')
            scoped='        if(deployment.modules().contains("pipe"))\n            ids=cn.iocoder.yudao.server.work.pipe.PipeCustomerMenus.restrict(ids,modules.baseMenuIds(),menus.getMenuList());\n'
            if scoped not in current:raise RuntimeError('Pipe menu scope hook missing')
            target=before/item;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(current.replace(scoped,''),'utf8')
            files.add(item)
        for item in sorted(files):
            target = after/item; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(source/item,target)
        result = subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--binary','--src-prefix=a/','--dst-prefix=b/','before','after'],cwd=folder,capture_output=True)
        if result.returncode not in (0,1): raise RuntimeError('Patch generation failed')
        content=result.stdout.replace(b'a/before/',b'a/').replace(b'b/after/',b'b/').replace(b'a/after/',b'a/').replace(b'b/before/',b'b/')
        candidate=folder/'candidate.patch'; candidate.write_bytes(content)
        subprocess.run(['git','apply','--reverse','--check',str(candidate)],cwd=source,check=True,capture_output=True)
        (ROOT/'patches'/('pipe-erp-'+name+'.patch')).write_bytes(content)
        print(name+': '+str(len(files))+' scoped pipe files packaged and reverse-verified')
