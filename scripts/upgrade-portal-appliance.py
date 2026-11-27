import sys,json,importlib.util,subprocess
from pathlib import Path
from work_api import ROOT
version=sys.argv[1] if len(sys.argv)>1 else '2026.11.26.3';release=ROOT/('deliverables/work-appliance-'+version);sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');old=Path(state['release']);_,manifest=manage.checked_release(release);oldcmd=manage.command(folder,state,old)
active=manage.sql(oldcmd,"SELECT (SELECT COUNT(*) FROM work_ai_studio_run WHERE status IN ('RUNNING','QUEUED'))+(SELECT COUNT(*) FROM work_workspace_report WHERE status IN ('RUNNING','QUEUED'))")
if active!='0':raise RuntimeError('Active tasks must complete before upgrade')
manage.migration_plan(oldcmd,manifest);spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
manage.run(oldcmd+['stop','web','api']);backup=manage.backup(folder,state,old);state.update(status='upgrading',pendingRelease=str(release),lastBackup=str(backup));manage.save(folder/'installation.json',state)
try:
 cmd=manage.command(folder,state,release);manage.migrate(cmd,release,manifest);installer.apply_configuration(folder,state);cmd=manage.command(folder,state,release)
 manage.run(cmd+['up','-d','--no-deps','superset','data-sync','bi-publisher','examples','maxkb'])
 next_state={**state,'release':str(release),'version':manifest['version'],'previousRelease':str(old)};next_state.pop('pendingRelease',None);manage.start(folder,next_state,release);manage.run(cmd+['exec','-T','web','nginx','-s','reload']);print('Independent employee portal deployed',flush=True)
except Exception:
 state['status']='upgrade-failed';manage.save(folder/'installation.json',state);raise
