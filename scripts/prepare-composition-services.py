from pathlib import Path
import json,secrets,subprocess
from work_api import ROOT,sql
p=ROOT/'deploy/migration-policy.json';d=json.loads(p.read_text('utf8'));d['migrations']['94-workspace-composition.sql']='common';p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n','utf8')
sql((ROOT/'deploy/mysql/94-workspace-composition.sql').read_text('utf8'))
env=ROOT/'.runtime/appliance/appliance.env';values=dict(line.split('=',1) for line in env.read_text('utf8').splitlines() if '=' in line)
key=values.get('WORK_COMPOSITION_READER') or secrets.token_hex(24)
if 'WORK_COMPOSITION_READER' not in values:
 with env.open('a',encoding='utf8') as f:f.write('WORK_COMPOSITION_READER='+key+'\n')
config={'host':'work-appliance-project-db-1','user':'work_composition_reader','password':key};(ROOT/'.runtime/appliance/project-reader.json').write_text(json.dumps(config),'utf8')
statement="CREATE USER IF NOT EXISTS 'work_composition_reader'@'%' IDENTIFIED BY '"+key+"';GRANT SELECT,SHOW VIEW ON work_development.* TO 'work_composition_reader'@'%';"
subprocess.run(['docker','exec','-i','work-appliance-project-db-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4'],input=statement.encode(),check=True,capture_output=True)
print('Shared sources schema and read-only development database access configured')
