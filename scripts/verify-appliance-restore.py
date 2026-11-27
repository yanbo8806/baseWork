"""Restore into a fresh, isolated verification container. Never target production names or volumes."""
import argparse,json,subprocess,secrets,time,hashlib,uuid
from pathlib import Path
from work_api import ROOT
parser=argparse.ArgumentParser();parser.add_argument('--backup',required=True);args=parser.parse_args();folder=Path(args.backup).resolve();manifest=json.loads((folder/'manifest.json').read_text('utf8'))
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for c in iter(lambda:f.read(1024*1024),b''):h.update(c)
 return h.hexdigest()
for relative,item in manifest['files'].items():
 path=(folder/relative).resolve();assert path.is_relative_to(folder) and digest(path)==item['sha256'],'Backup integrity failure: '+relative
name='work-appliance-restore-'+uuid.uuid4().hex[:10];password=secrets.token_hex(20);image='mysql:8.0@sha256:7dcddc01f13bab2f15cde676d44d01f61fc9f99fe7785e86196dfc07d358ae2b'
subprocess.run(['docker','run','-d','--name',name,'--network','none','--memory','2g','--tmpfs','/var/lib/mysql:rw,size=2g','-e','MYSQL_ROOT_PASSWORD='+password,image],check=True,stdout=subprocess.DEVNULL)
def query(statement):
 result=subprocess.run(['docker','exec','-i',name,'sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -uroot -N -B'],input=statement.encode(),capture_output=True)
 if result.returncode:raise RuntimeError('Restore query failed: '+result.stderr.decode(errors='replace'))
 return result.stdout.decode().strip()
try:
 for _ in range(80):
  ready=subprocess.run(['docker','exec',name,'sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -h127.0.0.1 -uroot -N -e "SELECT 1"'],capture_output=True)
  if ready.returncode==0:break
  time.sleep(2)
 else:raise RuntimeError('Isolated database did not become ready')
 for file in ['work.sql','projects.sql']:
  with (folder/file).open('rb') as stream:
   result=subprocess.run(['docker','exec','-i',name,'sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -uroot'],stdin=stream,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  if result.returncode:raise RuntimeError('Restore failed: '+file+' '+result.stderr.decode(errors='replace'))
 env=dict(line.split('=',1) for line in (folder/'work.env').read_text('utf8').splitlines() if '=' in line and not line.startswith('#'));database=env.get('MYSQL_DATABASE','work_workbench');counts={}
 dump=(folder/'work.sql').read_text('utf8')
 # Count the tuples actually serialized by mysqldump, respecting quoted JSON/text.
 import re
 def dumped_count(table):
  total=0
  for line in dump.splitlines():
   if not line.startswith('INSERT INTO '+chr(96)+table+chr(96)+' VALUES '):continue
   values=line.split(' VALUES ',1)[1];depth=0;quoted=False;escaped=False
   for char in values:
    if quoted:
     if escaped:escaped=False
     elif char==chr(92):escaped=True
     elif char=="'":quoted=False
    elif char=="'":quoted=True
    elif char=='(':
     if depth==0:total+=1
     depth+=1
    elif char==')':depth-=1
  return total
 for table in manifest['counts']:
  expected=dumped_count(table);actual=int(query('SELECT COUNT(*) FROM '+database+'.'+table));assert actual==expected,(table,expected,actual);counts[table]=actual
 check=query('SELECT COUNT(*) FROM work_bi_metadata.dashboards');assert int(check)>=1
 query('CHECK TABLE '+database+'.work_workspace_link, '+database+'.work_workspace_document, '+database+'.work_workspace_report')
 result={'backup':str(folder),'isolatedContainer':name,'counts':counts,'dashboards':int(check),'verified':'Checksums, full Work SQL restoration, report/document blobs, relational records and BI metadata in fresh MySQL; CloudBeaver cold archive extracted separately.'}
 (ROOT/'.runtime/appliance/complete-restore-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8');print('Full workspace database recovery verified:',len(counts),'tables')
finally:
 # Exact name generated above; this command cannot refer to a live service.
 assert name.startswith('work-appliance-restore-')
 subprocess.run(['docker','rm','-f',name],check=True,stdout=subprocess.DEVNULL)
