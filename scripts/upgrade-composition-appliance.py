"""Upgrade this demo installation once, migrating before switching configuration; keep recoverable backups."""
import sys,json,importlib.util,subprocess,datetime
from work_api import ROOT
release=ROOT/'deliverables/work-appliance-2026.11.25.9';sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');old=__import__('pathlib').Path(state['release']);_,manifest=manage.checked_release(release);oldcmd=manage.command(folder,state,old)
active=manage.sql(oldcmd,"SELECT (SELECT COUNT(*) FROM work_ai_studio_run WHERE status IN ('RUNNING','QUEUED'))+(SELECT COUNT(*) FROM work_workspace_report WHERE status IN ('RUNNING','QUEUED'))")
if active!='0':raise RuntimeError('Wait for existing AI/report tasks before upgrading')
manage.migration_plan(oldcmd,manifest)
spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
manage.run(oldcmd+['stop','web','api']);backup=manage.backup(folder,state,old)
with (backup/'project-databases.sql').open('wb') as out:
 r=subprocess.run(oldcmd+['exec','-T','project-db','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --single-transaction --hex-blob --set-gtid-purged=OFF --databases work_projects work_development work_bi_metadata'],stdout=out,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError('Project database backup failed')
state.update(status='upgrading',pendingRelease=str(release),lastBackup=str(backup));manage.save(folder/'installation.json',state)
try:
 cmd=manage.command(folder,state,release);manage.migrate(cmd,release,manifest)
 installer.apply_configuration(folder,state);cmd=manage.command(folder,state,release)
 values=json.loads((folder/'appliance-private.json').read_text('utf8'));manage.run(cmd+['exec','-T','project-db','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot'],input=("CREATE USER IF NOT EXISTS 'work_composition_reader'@'%' IDENTIFIED BY '"+values['compositionReader']+"'; GRANT SELECT,SHOW VIEW ON work_development.* TO 'work_composition_reader'@'%';").encode())
 manage.run(cmd+['up','-d','--no-deps','superset','data-sync','bi-publisher'])
 next_state={**state,'release':str(release),'version':manifest['version'],'previousRelease':str(old)};next_state.pop('pendingRelease',None);manage.start(folder,next_state,release)
 manage.run(cmd+['exec','-T','web','nginx','-s','reload']);print('Independent composition edition deployed',flush=True)
except Exception:
 state['status']='upgrade-failed';manage.save(folder/'installation.json',state);raise
