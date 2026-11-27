from work_api import ROOT,sql
import subprocess,datetime
folder=ROOT/'.runtime/appliance/portal-backups';folder.mkdir(exist_ok=True)
file=folder/('platform-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sql')
with file.open('wb') as stream:
 r=subprocess.run(['docker','exec','work-workbench-mysql-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqldump -uroot --single-transaction --hex-blob --set-gtid-purged=OFF "$MYSQL_DATABASE"'],stdout=stream,stderr=subprocess.PIPE)
 if r.returncode:raise RuntimeError('Database backup failed')
sql((ROOT/'deploy/mysql/95-work-application-center.sql').read_text('utf8'))
print('Additive application center schema applied after database backup')
