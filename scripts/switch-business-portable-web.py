"""Web-only rollout after verifying the API and migration artifacts are identical."""
import sys,json,hashlib,importlib.util
from work_api import ROOT
release=ROOT/'deliverables/work-appliance-2026.11.25.8';sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');_,manifest=manage.checked_release(release);old=__import__('pathlib').Path(state['release']);prior=json.loads((old/'release.json').read_text('utf8'))
assert manifest['migrations']==prior['migrations'] and manifest['files']['api/app.jar']==prior['files']['api/app.jar']
cmd=manage.command(folder,state,old);manage.migration_plan(cmd,manifest);snapshot=manage.backup(folder,state,old)
spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer);installer.apply_configuration(folder,state)
cmd=manage.command(folder,state,release);manage.run(cmd+['up','-d','--no-deps','web']);manage.wait_for(cmd,['web'],90);manage.run(cmd+['exec','-T','web','nginx','-s','reload'])
value=manage.sha(release/'release.json');existing=manage.sql(cmd,'SELECT manifest_sha256 FROM work_release_history WHERE version='+manage.quoted(manifest['version']));assert not existing or existing==value
if not existing:manage.sql(cmd,'INSERT INTO work_release_history(version,manifest_sha256) VALUES('+manage.quoted(manifest['version'])+','+manage.quoted(value)+')')
state.update(release=str(release),version=manifest['version'],previousRelease=str(old),lastBackup=str(snapshot),status='ready');manage.save(folder/'installation.json',state);print('Portable frontend deployed without restarting unchanged API',flush=True)
