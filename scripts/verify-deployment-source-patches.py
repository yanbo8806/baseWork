"""Replay platform -> screen -> deployment patches in an isolated directory, never the checkout."""
import json
import subprocess
import tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
lock=json.loads((root/'upstream-lock.json').read_text('utf8'))
paths={
    'frontend':['src/router/modules/remaining.ts','src/views/report/examples/index.vue','src/config/axios/service.ts',
                'src/views/Login/components/LoginForm.vue','src/views/Login/Login.vue','src/views/work/home/index.vue',
                'src/layout/components/ToolHeader.vue','src/views/work/brand/index.vue'],
    'backend':['yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/framework/storage/config/IotStorageInitRunner.java']
}
for name,modified in paths.items():
    source=root/lock[name]['path']
    with tempfile.TemporaryDirectory(prefix='deployment-replay-',dir=root/'.runtime/standalone') as temporary:
        target=Path(temporary).resolve();assert target.is_relative_to((root/'.runtime/standalone').resolve())
        for relative in modified:
            original=subprocess.run(['git','show',lock[name]['commit']+':'+relative],cwd=source,capture_output=True)
            if original.returncode==0:
                file=target/relative;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(original.stdout)
        subprocess.run(['git','apply',*['--include='+path for path in modified],str(root/lock[name]['patch'])],cwd=target,check=True,capture_output=True)
        for stage in ['telecom-screen-','deployment-']:
            patch=root/'patches'/(stage+name+'.patch')
            subprocess.run(['git','apply','--check',str(patch)],cwd=target,check=True,capture_output=True)
            subprocess.run(['git','apply',str(patch)],cwd=target,check=True,capture_output=True)
        subprocess.run(['git','apply','--reverse','--check',str(root/'patches'/('deployment-'+name+'.patch'))],cwd=target,check=True,capture_output=True)
        print(name+': shared platform, screen and edition changes replay successfully')
