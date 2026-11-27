from pathlib import Path
import tarfile,uuid,subprocess,json,time
from work_api import ROOT
backup=ROOT/'.runtime/appliance/backups/complete-20261125-191848';target=ROOT/'.runtime/appliance'/('database-restore-'+uuid.uuid4().hex[:10]);target.mkdir()
with tarfile.open(backup/'database-workspace.tar') as archive:
 for member in archive.getmembers():
  path=(target/member.name).resolve()
  if not path.is_relative_to(target.resolve()) or member.issym() or member.islnk():raise ValueError('Unsafe archive entry')
 archive.extractall(target,filter='data')
assert (target/'.data').is_dir() and (target/'GlobalConfiguration/.dbeaver/data-sources.json').is_file()
name='work-db-restore-'+uuid.uuid4().hex[:8]
subprocess.run(['docker','run','-d','--name',name,'--network','none','--memory','2g','-v',str(target)+':/opt/cloudbeaver/workspace','-v',str(backup/'cloudbeaver.conf')+':/opt/cloudbeaver/conf/cloudbeaver.conf:ro','work-appliance-database:26.2.5'],check=True,stdout=subprocess.DEVNULL)
try:
 for _ in range(60):
  r=subprocess.run(['docker','exec',name,'bash','-c','echo > /dev/tcp/127.0.0.1/8978'],capture_output=True)
  if r.returncode==0:break
  time.sleep(2)
 else:raise RuntimeError('Restored database workspace did not start')
 log=subprocess.check_output(['docker','logs',name],stderr=subprocess.STDOUT).decode(errors='replace')
 assert 'Database may be already in use' not in log
 result={'archive':str(backup/'database-workspace.tar'),'restoredDirectory':str(target),'isolatedContainer':name,'verified':'Cold database workspace extracted; H2 metadata and saved connections booted in a separate network-isolated server without production ports.'}
 (ROOT/'.runtime/appliance/database-workspace-restore-verification.json').write_text(json.dumps(result,indent=2),'utf8');print('Cold database workspace recovery and isolated server startup passed.')
finally:subprocess.run(['docker','rm','-f',name],check=True,stdout=subprocess.DEVNULL)
