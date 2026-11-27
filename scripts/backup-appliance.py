"""Consistent database snapshots plus configuration; no database resets or destructive restore."""
from pathlib import Path
import subprocess,datetime,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
destination=ROOT/'.runtime/appliance/backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S');destination.mkdir(parents=True)
env=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text(encoding='utf8').splitlines() if '=' in line and not line.startswith('#'))
for name,container,databases in [('work','work-workbench-mysql-1',[env.get('MYSQL_DATABASE','work_workbench')]),('projects','work-appliance-project-db-1',['work_projects','work_development','work_bi_metadata'])]:
    with (destination/(name+'.sql')).open('wb') as output:
        result=subprocess.run(['docker','exec',container,'sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump -uroot --single-transaction --routines --triggers --set-gtid-purged=OFF --databases '+ ' '.join(databases)],stdout=output,stderr=subprocess.PIPE)
    if result.returncode:raise RuntimeError('Database backup failed: '+name)
for source in [ROOT/'.runtime/appliance/appliance.env',ROOT/'deploy/.env']:
    shutil.copyfile(source,destination/('appliance.env' if source.name=='appliance.env' else 'work.env'))
for name in ['cloudbeaver.conf','connections.json']:
    shutil.copyfile(ROOT/'.runtime/appliance'/name,destination/name)
manifest={p.name:{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in destination.iterdir() if p.is_file()}
(destination/'manifest.json').write_text(json.dumps({'createdAt':datetime.datetime.now().isoformat(),'files':manifest,'containsSecrets':True,'scope':'Work database including report snapshots; project database and Superset metadata; deployment configuration. CloudBeaver personal SQL files and other platform uploaded assets require separate volume/file backup.'},indent=2),encoding='utf8')
print('Backup created:',destination)
