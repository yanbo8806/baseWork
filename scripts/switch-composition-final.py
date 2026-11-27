import sys,json,importlib.util
from work_api import ROOT
release=ROOT/'deliverables/work-appliance-2026.11.25.10';sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');_,manifest=manage.checked_release(release);old=__import__('pathlib').Path(state['release']);prior=json.loads((old/'release.json').read_text('utf8'));assert manifest['migrations']==prior['migrations'] and manifest['files']['api/app.jar']==prior['files']['api/app.jar']
spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer);installer.apply_configuration(folder,state)
cmd=manage.command(folder,state,release);manage.run(cmd+['up','-d','--no-deps','web']);manage.wait_for(cmd,['web'],90);manage.run(cmd+['exec','-T','web','nginx','-s','reload'])
value=manage.sha(release/'release.json');manage.sql(cmd,'INSERT INTO work_release_history(version,manifest_sha256) VALUES('+manage.quoted(manifest['version'])+','+manage.quoted(value)+')');state.update(release=str(release),version=manifest['version'],previousRelease=str(old),status='ready');manage.save(folder/'installation.json',state);print('Final composition frontend deployed',flush=True)
