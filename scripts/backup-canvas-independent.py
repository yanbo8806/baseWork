import sys,json,subprocess,datetime,hashlib
from work_api import ROOT
folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));release=__import__('pathlib').Path(state['release']);sys.path.insert(0,str(release));import manage
dest=manage.backup(folder,state,release)
with (dest/'project-databases.sql').open('wb') as out:
 r=subprocess.run(['docker','exec','work-private-97ee9f182f94-project-db-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump -uroot --single-transaction --routines --triggers --hex-blob --set-gtid-purged=OFF --databases work_projects work_development work_bi_metadata'],stdout=out,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError('Project database snapshot failed')
(ROOT/'.runtime/appliance/canvas-backup-standalone.json').write_text(json.dumps({'path':str(dest),'createdAt':datetime.datetime.now().isoformat(),'projectBytes':(dest/'project-databases.sql').stat().st_size},indent=2),'utf8')
print('Independent business and project backup ready')
