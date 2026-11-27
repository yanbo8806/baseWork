"""Customer-side install/upgrade CLI. No source checkout, Java, Node or pip packages required."""
import argparse
import base64
import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tarfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

def save(path, value):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), 'utf8')
    temp.replace(path)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def checked_release(path):
    path=Path(path).resolve()
    manifest=json.loads((path/'release.json').read_text('utf8'))
    if manifest.get('schema')!=1 or manifest.get('databaseTrack')!='work-common-clean-v1': raise ValueError('Unsupported release format')
    for relative, expected in manifest['files'].items():
        file=(path/relative).resolve()
        if not file.is_relative_to(path) or not file.is_file() or sha(file)!=expected: raise ValueError('Release integrity check failed: '+relative)
    return path,manifest

def load_install(path):
    path=Path(path).resolve()
    value=json.loads((path/'installation.json').read_text('utf8'))
    if value.get('mode')!='standalone' or not re.fullmatch(r'work-private-[a-f0-9]{12}',value.get('project','')): raise ValueError('Not an installer-owned standalone directory')
    if value.get('databaseTrack')!='work-common-clean-v1': raise ValueError('Unknown customer migration track')
    return path,value

def compose_env(folder, state, release):
    values=json.loads((folder/'private-env.json').read_text('utf8'))
    # Persist one connector wrapping key per installation, including upgrades from older releases.
    if 'WORK_CONNECTOR_MASTER_KEY' not in values:
        values['WORK_CONNECTOR_MASTER_KEY']=base64.b64encode(secrets.token_bytes(32)).decode('ascii')
        save(folder/'private-env.json',values)
    values.update(COMPOSE_PROJECT_NAME=state['project'], WORK_RELEASE_DIR=release.as_posix(),
                  WORK_CUSTOMER_DIR=folder.as_posix(),WORK_INSTALLATION_ID=state['installationId'],
                  WORK_FIXED_TENANT_ID=str(state['tenantId']),WORK_MODULES=','.join(state['modules']),
                  WORK_WEB_PORT=str(state['port']),WORK_BIND_ADDRESS=state['bind'])
    # Values are installer-created, not shell fragments. Always invoke subprocesses as argument arrays.
    for value in values.values():
        if any(char in str(value) for char in ['\n','\r','"','$']): raise ValueError('Unsupported configuration character')
    path=folder/'compose.env'
    path.write_text('\n'.join(key+'="'+str(value)+'"' for key,value in values.items())+'\n','utf8')
    try: path.chmod(0o600)
    except OSError: pass
    return path

def command(folder,state,release):
    envfile=compose_env(folder,state,release)
    cmd=['docker','compose','--project-name',state['project'],'--env-file',str(envfile),'-f',str(release/'compose.yaml')]
    if (folder/'ocr-compose.json').is_file(): cmd+=['-f',str(folder/'ocr-compose.json')]
    if (folder/'appliance-compose.json').is_file(): cmd+=['-f',str(folder/'appliance-compose.json')]
    return cmd

def run(command, **kwargs):
    result=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kwargs)
    if result.returncode:
        # MySQL might echo secret-bearing SQL. Do not print SQL stderr or environment contents.
        raise RuntimeError('Command failed ('+str(result.returncode)+'): '+ ' '.join(command[:2]) + '; inspect this customer installation privately')
    return result.stdout

def sql(cmd, statement):
    return run(cmd+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -N -B -uroot "$MYSQL_DATABASE"'],input=statement.encode('utf8')).decode('utf8').strip()

def quoted(value):
    return "'"+str(value).replace('\\','\\\\').replace("'","''")+"'"

def wait_for(cmd, services, timeout=420):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        ready=True
        for service in services:
            identifier=run(cmd+['ps','-q',service]).decode().strip()
            if not identifier: ready=False; continue
            status=run(['docker','inspect','--format','{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}',identifier]).decode().strip()
            if status not in ['healthy','running']: ready=False
        if ready: return
        time.sleep(3)
    raise RuntimeError('Customer services did not become healthy; left intact for diagnosis')

def validate_modules(release, requested):
    catalog=json.loads((release/'modules.json').read_text('utf8'))
    available={item['code']:item for item in catalog['modules']}
    result=set()
    def add(code):
        if code not in available: raise ValueError('Unknown module '+code)
        if code in result: return
        result.add(code)
        for dependency in available[code]['dependencies']: add(dependency)
    for code in requested: add(code)
    # These modules depend on external workers/hardware/model servers, not present in the baseline deployment.
    external=result.intersection({'ai1','iot'})
    if external: raise ValueError('Module(s) need an additional reviewed service deployment: '+','.join(sorted(external)))
    if not result: raise ValueError('Select at least one business module')
    return sorted(result)

def initialize(args, release, manifest):
    folder=Path(args.instance).resolve()
    if folder.exists(): raise ValueError('Installation directory already exists; use upgrade/start. Nothing was overwritten.')
    if folder==release or folder in release.parents or release in folder.parents: raise ValueError('Keep releases and customer data in separate directories')
    if not args.company or len(args.company)>30: raise ValueError('Company name must be 1-30 characters')
    if not re.fullmatch(r'[a-zA-Z0-9]{4,30}',args.username): raise ValueError('Administrator username must be alphanumeric, 4-30 characters')
    if not 1024<=args.port<=65535 or args.port==8080: raise ValueError('Choose a customer port other than the existing SaaS port 8080')
    modules=validate_modules(release,args.modules.split(','))
    public=args.public_url or 'http://localhost:'+str(args.port)
    if not re.fullmatch(r'https?://[a-zA-Z0-9.:-]+',public): raise ValueError('Provide a valid public base URL')
    folder.mkdir(parents=True)
    identifier=uuid.uuid4().hex
    state={'schema':1,'mode':'standalone','installationId':identifier,'project':'work-private-'+identifier[:12],
           'tenantId':10001,'modules':modules,'port':args.port,'bind':args.bind,'company':args.company,
           'databaseTrack':'work-common-clean-v1','release':str(release),'version':manifest['version'],'status':'prepared'}
    save(folder/'installation.json',state)
    save(folder/'private-env.json',{'MYSQL_ROOT_PASSWORD':secrets.token_urlsafe(30),'MYSQL_PASSWORD':secrets.token_urlsafe(30),'REDIS_PASSWORD':secrets.token_urlsafe(30)})
    save(folder/'bootstrap-admin.json',{'username':args.username,'password':secrets.token_urlsafe(10),'company':args.company,'accountCount':100,'publicUrl':public})
    for file in ['private-env.json','bootstrap-admin.json']:
        try: (folder/file).chmod(0o600)
        except OSError: pass
    shutil.copytree(release/'defaults/branding',folder/'branding')
    brand=json.loads((folder/'branding/presets/work.json').read_text('utf8'))
    brand.update(name=args.company,company=args.company,loginTitle='登录'+args.company,copyright=args.company)
    brand['titles']['系统管理']='企业管理';brand['titles']['平台管理']='企业管理'
    save(folder/'branding/current.json',brand)
    cmd=command(folder,state,release)
    run(cmd+['up','-d','mysql','redis']);wait_for(cmd,['mysql','redis'],240)
    count=sql(cmd,"SELECT COUNT(*) FROM information_schema.tables WHERE table_schema=DATABASE()")
    if count!='0': raise RuntimeError('Refusing to bootstrap a non-empty database; no existing tables were cleared')
    sql(cmd,(release/'schema/base.sql').read_text('utf8'))
    sql(cmd,(release/'schema/quartz.sql').read_text('utf8'))
    sql(cmd,"CREATE TABLE work_deployment_installation (id INT PRIMARY KEY,installation_id VARCHAR(64) NOT NULL,tenant_id BIGINT NOT NULL,initialized BOOLEAN NOT NULL DEFAULT FALSE); INSERT INTO work_deployment_installation VALUES(1,"+quoted(identifier)+",10001,0)")
    migrate(cmd,release,manifest,baseline=True)
    state['status']='schema-ready';save(folder/'installation.json',state)
    start(folder,state,release)
    print('Administrator credentials are saved privately in',folder/'bootstrap-admin.json','; change password after login.')

def migration_plan(cmd,manifest,baseline=False):
    existing={}
    output=sql(cmd,'SELECT name,source_checksum,checksum FROM work_customer_migration ORDER BY name')
    for line in output.splitlines():
        name,source_hash,effective_hash=line.split('\t'); existing[name]=(source_hash,effective_hash)
    supplied={row['name']:row for row in manifest['migrations']}
    for name,hashes in existing.items():
        row=supplied.get(name)
        if not row or hashes!=(row['sourceSha256'],row['sha256']): raise ValueError('Historical migration changed or removed: '+name)
    pending=[row for row in manifest['migrations'] if row['name'] not in existing]
    if not baseline and existing and any(row['name']<=max(existing) for row in pending): raise ValueError('New migration was inserted into historical sequence')
    return pending

def migrate(cmd,release,manifest,baseline=False):
    sql(cmd,'CREATE TABLE IF NOT EXISTS work_customer_migration (name VARCHAR(160) PRIMARY KEY,source_checksum CHAR(64) NOT NULL,checksum CHAR(64) NOT NULL,applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)')
    pending=migration_plan(cmd,manifest,baseline)
    for row in pending:
        content=(release/'migrations'/row['name']).read_text('utf8')
        if content.strip() and not content.strip().startswith('-- Demonstration-only'):
            sql(cmd,content)
        sql(cmd,'INSERT INTO work_customer_migration(name,source_checksum,checksum) VALUES('+','.join(quoted(v) for v in [row['name'],row['sourceSha256'],row['sha256']])+')')
        print('Skipped demo' if row['policy']=='demo' else 'Applied',row['name'],flush=True)

def start(folder,state,release):
    cmd=command(folder,state,release)
    run(cmd+['up','-d','mysql','redis']);wait_for(cmd,['mysql','redis'],240)
    run(cmd+['up','-d','--no-deps','api']);wait_for(cmd,['api'])
    run(cmd+['up','-d','--no-deps','web']);wait_for(cmd,['web'],90)
    release_hash=sha(release/'release.json')
    recorded=sql(cmd,'SELECT manifest_sha256 FROM work_release_history WHERE version='+quoted(state['version']))
    if recorded and recorded!=release_hash: raise ValueError('This release version already exists with different contents')
    if not recorded:
        sql(cmd,'INSERT INTO work_release_history(version,manifest_sha256) VALUES('+quoted(state['version'])+','+quoted(release_hash)+')')
    state['status']='ready';save(folder/'installation.json',state)
    print('Ready: http://localhost:'+str(state['port'])+' (single-enterprise; SaaS installation untouched)',flush=True)

def backup(folder,state,release):
    cmd=command(folder,state,release)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]
    destination=folder/'backups'/stamp;destination.mkdir(parents=True)
    with (destination/'database.sql').open('wb') as out:
        task=subprocess.run(cmd+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysqldump --single-transaction --routines --events --triggers --hex-blob --no-tablespaces --set-gtid-purged=OFF -uroot "$MYSQL_DATABASE"'],stdout=out,stderr=subprocess.PIPE)
        if task.returncode: raise RuntimeError('Customer database backup failed; no upgrade performed')
    if (destination/'database.sql').stat().st_size<100: raise RuntimeError('Database backup is unexpectedly empty')
    with tarfile.open(destination/'customer-files.tar.gz','w:gz') as archive:
        for relative in ['branding','installation.json','private-env.json','bootstrap-admin.json']:
            if (folder/relative).exists(): archive.add(folder/relative,arcname=relative)
    save(destination/'backup.json',{'version':state['version'],'release':str(release),'installationId':state['installationId'],
                                 'files':{file.name:sha(file) for file in destination.iterdir() if file.is_file()}})
    print('Recoverable backup:',destination,flush=True)
    return destination

def upgrade(folder,state,release,manifest):
    previous=Path(state['release']).resolve(); old_cmd=command(folder,state,previous)
    if state.get('status')=='upgrade-failed' and state.get('pendingRelease')!=str(release):
        raise ValueError('Resolve the failed upgrade with the same release or recover the backup before selecting another version')
    if not (folder/'branding').is_dir(): raise ValueError('Customer files directory is missing')
    new_modules=validate_modules(release,state['modules'])
    if set(new_modules)!=set(state['modules']): raise ValueError('New module dependencies require explicit deployment configuration before upgrading')
    # Fail before downtime if history is inconsistent or this is the wrong database.
    if sql(old_cmd,'SELECT installation_id FROM work_deployment_installation WHERE id=1')!=state['installationId']:
        raise RuntimeError('Customer database identity mismatch')
    migration_plan(old_cmd,manifest)
    state['status']='upgrading';save(folder/'installation.json',state)
    run(old_cmd+['stop','web','api'])
    saved_backup=None
    try:
        saved_backup=backup(folder,state,previous)
        if not state.get('preUpgradeBackup'): state['preUpgradeBackup']=str(saved_backup)
        save(folder/'installation.json',state)
        cmd=command(folder,state,release)
        # Verify installation binding before any shared migration.
        marker=sql(cmd,'SELECT installation_id FROM work_deployment_installation WHERE id=1')
        if marker!=state['installationId']: raise RuntimeError('Customer database identity mismatch')
        migrate(cmd,release,manifest)
        next_state={**state,'release':str(release),'version':manifest['version'],'modules':new_modules,'previousRelease':str(previous),'lastBackup':str(saved_backup)}
        next_state.pop('pendingRelease',None)
        next_state.pop('preUpgradeBackup',None)
        start(folder,next_state,release)
        save(folder/'installation.json',next_state)
    except Exception as error:
        # DDL may have committed. Never restart an old binary or delete/reinitialize customer data automatically.
        try: run(command(folder,state,release)+['stop','web','api'])
        except Exception: pass
        state['status']='upgrade-failed';state['pendingRelease']=str(release);state['lastBackup']=str(saved_backup) if saved_backup else None
        state['failureType']=type(error).__name__
        save(folder/'installation.json',state)
        raise RuntimeError('Upgrade stopped safely; database/files retained. Inspect backup and retry the same release. Do not re-run install.')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['install','start','resume','upgrade','backup','stop','status'])
    parser.add_argument('--instance',required=True)
    parser.add_argument('--release',default=str(Path(__file__).resolve().parent))
    parser.add_argument('--company')
    parser.add_argument('--username',default='admin')
    parser.add_argument('--modules',default='screen')
    parser.add_argument('--port',type=int,default=8180)
    parser.add_argument('--bind',default='127.0.0.1',choices=['127.0.0.1','0.0.0.0'])
    parser.add_argument('--public-url')
    args=parser.parse_args()
    if args.action=='install':
        release,manifest=checked_release(args.release);initialize(args,release,manifest);return
    folder,state=load_install(args.instance)
    if args.action=='upgrade':
        release,manifest=checked_release(args.release);upgrade(folder,state,release,manifest);return
    release,manifest=checked_release(state['release'])
    if args.action=='status':
        print(json.dumps({k:state[k] for k in ['mode','company','version','modules','port','status']},ensure_ascii=False,indent=2));return
    if args.action=='start':
        if state['status'] not in ['ready','stopped']: raise RuntimeError('Incomplete install/upgrade needs review; refusing to start an inconsistent version')
        start(folder,state,release)
    elif args.action=='resume':
        if state['status']!='schema-ready': raise RuntimeError('Resume is only safe after the complete initial schema was recorded; otherwise review the installation failure')
        cmd=command(folder,state,release)
        if sql(cmd,'SELECT installation_id FROM work_deployment_installation WHERE id=1')!=state['installationId']: raise RuntimeError('Installation identity mismatch')
        migration_plan(cmd,manifest)
        start(folder,state,release)
    elif args.action=='backup': backup(folder,state,release)
    elif args.action=='stop':
        run(command(folder,state,release)+['stop'])
        if state['status'] in ['ready','stopped']: state['status']='stopped'
        save(folder/'installation.json',state)
        print('Stopped only this customer installation; all volumes and data retained.')

if __name__=='__main__':
    try: main()
    except Exception as error: print(str(error),file=sys.stderr);sys.exit(1)
