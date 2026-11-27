"""Keep nested checkout additions reproducible without capturing unrelated changes."""
from pathlib import Path
import tempfile,subprocess,shutil
ROOT=Path(__file__).resolve().parents[1]
groups={'backend':('app/yudao',[*list((ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/appliance').glob('*.java')),*list((ROOT/'app/yudao/yudao-server/src/test/java/cn/iocoder/yudao/server/work/appliance').glob('*.java'))]),'frontend':('app/yudao-ui-admin-vue3',list((ROOT/'app/yudao-ui-admin-vue3/src/views/work/appliance').glob('*.vue')))}
for name,(checkout,files) in groups.items():
    with tempfile.TemporaryDirectory(prefix='work-appliance-source-') as tmp:
        target=Path(tmp);subprocess.run(['git','init','-q'],cwd=target,check=True)
        if name=='frontend':
            relative=Path('src/branding/offline-icons.ts');destination=target/relative;destination.parent.mkdir(parents=True,exist_ok=True)
            baseline=ROOT/'.runtime/appliance/baselines/offline-icons.ts'
            if baseline.exists():shutil.copyfile(baseline,destination)
            else:
                shutil.copyfile(ROOT/checkout/relative,destination)
                subprocess.run(['git','apply','--reverse','--include='+str(relative).replace(chr(92),'/'),str(ROOT/'patches/appliance-frontend.patch')],cwd=target,check=True)
            subprocess.run(['git','add','.'],cwd=target,check=True)
            shutil.copyfile(ROOT/checkout/relative,destination)
        for source in files:
            dest=target/source.relative_to(ROOT/checkout);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
        subprocess.run(['git','add','-N','.'],cwd=target,check=True)
        patch=ROOT/('patches/appliance-'+name+'.patch');patch.write_bytes(subprocess.check_output(['git','diff','--binary'],cwd=target))
        subprocess.run(['git','apply','--reverse','--check',str(patch)],cwd=target,check=True)
        print(name,len(files),'source files exported')
