"""Save only deployment-edition edits after existing platform/screen patches; never stage repositories."""
from pathlib import Path
import shutil
import subprocess
import tempfile

root=Path(__file__).resolve().parents[1]
if (root/'patches/safety-screen-frontend.patch').is_file():
    raise RuntimeError('Safety products are a later source layer. Keep edition baselines unchanged and use package-safety-sources.py for those edits.')
baseline=root/'.runtime/standalone/baseline'
backend=root/'app/yudao'
frontend=root/'app/yudao-ui-admin-vue3'
work='yudao-server/src/main/java/cn/iocoder/yudao/server/work/'
tasks=[('frontend',frontend,{
    'src/views/Login/components/LoginForm.vue':'LoginForm.vue',
    'src/views/Login/Login.vue':'Login.vue',
    'src/views/work/home/index.vue':'home.vue',
    'src/layout/components/ToolHeader.vue':'ToolHeader.vue',
    'src/views/work/brand/index.vue':'brand.vue',
    'src/views/screen/instances/index.vue':'screen-instances.vue',
},[]),('backend',backend,{
    'yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/framework/storage/config/IotStorageInitRunner.java':'IotStorageInitRunner.java'
},[work+name+'.java' for name in ['WorkDeployment','WorkDeploymentController','WorkStandaloneFilter','WorkDeploymentWebConfiguration','WorkStandaloneInitializer','WorkDeploymentReadiness']]+[
    'yudao-server/src/test/java/cn/iocoder/yudao/server/work/WorkDeploymentTest.java'
])]
for name,source,modified,added in tasks:
    with tempfile.TemporaryDirectory(prefix='deployment-patch-',dir=root/'.runtime/standalone') as temporary:
        folder=Path(temporary).resolve()
        assert folder.is_relative_to((root/'.runtime/standalone').resolve())
        before,after=folder/'before',folder/'after';before.mkdir();after.mkdir()
        for relative,filename in modified.items():
            (before/relative).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(baseline/filename,before/relative)
        for relative in [*modified,*added]:
            (after/relative).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source/relative,after/relative)
        result=subprocess.run(['git','-c','core.autocrlf=false','diff','--no-index','--binary','--src-prefix=a/','--dst-prefix=b/','before','after'],cwd=folder,capture_output=True)
        if result.returncode not in [0,1]: raise RuntimeError('Could not generate task patch')
        content=result.stdout.replace(b'a/before/',b'a/').replace(b'b/after/',b'b/').replace(b'a/after/',b'a/').replace(b'b/before/',b'b/')
        patch=root/'patches'/('deployment-'+name+'.patch');patch.write_bytes(content)
        subprocess.run(['git','apply','--reverse','--check',str(patch)],cwd=source,check=True,capture_output=True)
        print('Verified deployment-only patch:',name)
