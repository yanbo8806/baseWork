"""Portable recovery backup of the deployed workspace, including tool workspace files.

Databases use a consistent InnoDB transaction per database server. These snapshots
are independent timestamps; do not use this to claim a distributed atomic backup.
"""
from pathlib import Path
import subprocess,datetime,json,hashlib,shutil
from work_api import ROOT,sql
destination=ROOT/'.runtime/appliance/backups'/('complete-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));destination.mkdir(parents=True)
env=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text('utf8').splitlines() if '=' in line and not line.startswith('#'))
for name,container,databases in [('work','work-workbench-mysql-1',[env.get('MYSQL_DATABASE','work_workbench')]),('projects','work-appliance-project-db-1',['work_projects','work_development','work_bi_metadata'])]:
 with (destination/(name+'.sql')).open('wb') as out:
  result=subprocess.run(['docker','exec',container,'sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump -uroot --single-transaction --routines --triggers --hex-blob --set-gtid-purged=OFF --databases '+' '.join(databases)],stdout=out,stderr=subprocess.PIPE)
  if result.returncode:raise RuntimeError('Database backup failed: '+name)
for source,name in [(ROOT/'deploy/.env','work.env'),(ROOT/'.runtime/appliance/appliance.env','appliance.env'),(ROOT/'.runtime/appliance/cloudbeaver.conf','cloudbeaver.conf'),(ROOT/'.runtime/appliance/connections.json','connections.json')]:shutil.copyfile(source,destination/name)
shutil.copytree(ROOT/'branding',destination/'branding')
# H2 and personal SQL files are backed up while the database UI is stopped, never copied hot.
subprocess.run(['docker','stop','work-appliance-cloudbeaver-1'],check=True,stdout=subprocess.DEVNULL)
try:
 with (destination/'database-workspace.tar').open('wb') as out:
  result=subprocess.run(['docker','run','--rm','--network','none','--volumes-from','work-appliance-cloudbeaver-1:ro','--entrypoint','tar','work-appliance-database:26.2.5','-C','/opt/cloudbeaver/workspace','-cf','-','.'],stdout=out,stderr=subprocess.PIPE)
  if result.returncode:raise RuntimeError('Database workspace backup failed')
finally:subprocess.run(['docker','start','work-appliance-cloudbeaver-1'],check=True,stdout=subprocess.DEVNULL)
counts={}
for table in ['system_users','work_workspace_app','work_workspace_model','work_workspace_row','work_workspace_document','work_workspace_report','work_workspace_audit']:
 counts[table]=int(sql('SELECT COUNT(*) FROM '+table).strip())
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
files={p.relative_to(destination).as_posix():{'bytes':p.stat().st_size,'sha256':digest(p)} for p in destination.rglob('*') if p.is_file()}
(destination/'manifest.json').write_text(json.dumps({'createdAt':datetime.datetime.now().isoformat(),'containsSecrets':True,'counts':counts,'files':files,'scope':'Complete Work SQL database; project databases and BI metadata; cold CloudBeaver workspace; deployment and branding files. Other optional services such as MaxKB, vector stores and OCR require their own backups.'},ensure_ascii=False,indent=2),'utf8')
print('Recovery backup:',destination)
