"""Create local deployment material once; preserve all passwords and existing databases."""
from pathlib import Path
import json,secrets,subprocess
ROOT=Path(__file__).resolve().parents[1]
folder=ROOT/'.runtime/appliance';folder.mkdir(parents=True,exist_ok=True)
env=folder/'appliance.env'
if not env.exists():
    env.write_text('\n'.join(k+'='+v for k,v in {
        'WORK_PROJECT_DB_ROOT':secrets.token_hex(24),'WORK_PROJECT_DB_DEV':secrets.token_hex(24),
        'WORK_PROJECT_DB_READ':secrets.token_hex(24),'WORK_BI_SECRET':secrets.token_hex(48),
        'WORK_BI_DB_PASSWORD':secrets.token_hex(24),'WORK_CB_ADMIN':'work_recovery',
        'WORK_CB_PASSWORD':secrets.token_hex(24)
    }.items())+'\n',encoding='utf8')
values=dict(line.split('=',1) for line in env.read_text(encoding='utf8').splitlines() if '=' in line)
if 'WORK_EXPORT_DB_PASSWORD' not in values:
    values['WORK_EXPORT_DB_PASSWORD']=secrets.token_hex(24)
    with env.open('a',encoding='utf8') as stream:stream.write('WORK_EXPORT_DB_PASSWORD='+values['WORK_EXPORT_DB_PASSWORD']+'\n')
platform=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text(encoding='utf8').splitlines() if '=' in line and not line.startswith('#'))
source_db=platform.get('MYSQL_DATABASE','work_workbench')
if 'WORK_SOURCE_DB' not in values:
    with env.open('a',encoding='utf8') as stream:stream.write('WORK_SOURCE_DB='+source_db+'\n')
if 'WORK_COMPOSITION_READER' not in values:
    values['WORK_COMPOSITION_READER']=secrets.token_hex(24)
    with env.open('a',encoding='utf8') as stream:stream.write('WORK_COMPOSITION_READER='+values['WORK_COMPOSITION_READER']+'\n')
if 'WORK_APP_DB_PASSWORD' not in values:
    values['WORK_APP_DB_PASSWORD']=secrets.token_hex(24)
    with env.open('a',encoding='utf8') as stream:stream.write('WORK_APP_DB_PASSWORD='+values['WORK_APP_DB_PASSWORD']+'\n')
import re
if not re.fullmatch(r'[a-zA-Z0-9_]+',source_db):raise ValueError('Invalid source database name')
from work_api import sql as platform_sql
platform_sql("CREATE OR REPLACE SQL SECURITY DEFINER VIEW work_export_project_ledger AS SELECT r.id,a.name AS application_name,r.data_json FROM work_workspace_record r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id=1; CREATE OR REPLACE SQL SECURITY DEFINER VIEW work_export_survey_summary AS SELECT a.id,a.name,a.published_version,(SELECT COUNT(*) FROM work_form_submission s WHERE s.app_id=a.id AND s.tenant_id=a.tenant_id) AS responses FROM work_form_app a WHERE a.tenant_id=1; CREATE USER IF NOT EXISTS 'work_workspace_export'@'%' IDENTIFIED BY '"+values['WORK_EXPORT_DB_PASSWORD']+"'; GRANT SELECT ON `"+source_db+"`.work_export_project_ledger TO 'work_workspace_export'@'%'; GRANT SELECT ON `"+source_db+"`.work_export_survey_summary TO 'work_workspace_export'@'%';")
if subprocess.run(['docker','network','inspect','work-appliance-source'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL).returncode:
    subprocess.run(['docker','network','create','--internal','work-appliance-source'],check=True,stdout=subprocess.DEVNULL)
container=platform.get('COMPOSE_PROJECT_NAME','work-workbench')+'-mysql-1'
networks=json.loads(subprocess.check_output(['docker','inspect',container]))[0]['NetworkSettings']['Networks']
if 'work-appliance-source' not in networks:subprocess.run(['docker','network','connect','--alias','work-source','work-appliance-source',container],check=True)
sql="""CREATE DATABASE IF NOT EXISTS work_projects CHARACTER SET utf8mb4;
CREATE DATABASE IF NOT EXISTS work_bi_metadata CHARACTER SET utf8mb4;
CREATE DATABASE IF NOT EXISTS work_development CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'project_developer'@'%' IDENTIFIED BY '{WORK_PROJECT_DB_DEV}';
CREATE USER IF NOT EXISTS 'project_analyst'@'%' IDENTIFIED BY '{WORK_PROJECT_DB_READ}';
CREATE USER IF NOT EXISTS 'work_bi'@'%' IDENTIFIED BY '{WORK_BI_DB_PASSWORD}';
CREATE USER IF NOT EXISTS 'work_app_developer'@'%' IDENTIFIED BY '{WORK_APP_DB_PASSWORD}';
CREATE USER IF NOT EXISTS 'work_composition_reader'@'%' IDENTIFIED BY '{WORK_COMPOSITION_READER}';
GRANT SELECT,SHOW VIEW ON work_development.* TO 'work_composition_reader'@'%';
GRANT ALL ON work_projects.* TO 'project_developer'@'%';
GRANT SELECT,SHOW VIEW ON work_projects.* TO 'project_analyst'@'%';
GRANT ALL ON work_bi_metadata.* TO 'work_bi'@'%';
GRANT ALL ON work_development.* TO 'work_app_developer'@'%';
""".format(**values)
(folder/'init.sql').write_text(sql,encoding='utf8')
command=['docker','run','--rm','--entrypoint','cat','dbeaver/cloudbeaver@sha256:ca5b72170e4247aaa60984d59efe4e979cb29c7ebfd351694fd56aaa1ad03d60','/opt/cloudbeaver/conf/cloudbeaver.conf']
raw=subprocess.check_output(command,cwd=ROOT).decode('utf8')
# Upstream config is JSONC (unquoted keys). Append an overriding app config before its final brace.
import re
raw=re.sub(r'(?m)^(\s*)([\w.\-]+):',lambda m:m[1]+json.dumps(m[2])+':',raw)
config=json.loads(raw)
config['server']['rootURI']='/workspace/database/'
config['server']['serviceURI']='/api/'
config['server']['productSettings']['core.localization.language']='zh'
config['app'].update({'anonymousAccessEnabled':False,'supportsCustomConnections':False,'enabledAuthProviders':['local','reverseProxy'],'resourceQuotas':{'sqlMaxRunningQueries':4,'sqlResultSetRowsLimit':10000,'sqlTextPreviewMaxLength':4096},'authConfigurations':[{'id':'work-proxy','provider':'reverseProxy','displayName':'Work 平台账号','disabled':False,'parameters':{'user-header':'X-User','team-header':'X-Team','auto-user-provisioning':True,'team-delimiter':','}}]})
(folder/'cloudbeaver.conf').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf8')
def connection(name,database,user,password,readonly):
    return {'provider':'mysql','driver':'mysql8','name':name,'configuration':{'host':'project-db','port':'3306','database':database,'url':'jdbc:mysql://project-db:3306/'+database+'?allowPublicKeyRetrieval=true&useSSL=false','user':user,'password':password},'save-password':True,'read-only':readonly}
connections={'folders':{},'connections':{
    'work-projects':connection('Work 分析快照（只读，每30秒同步）','work_projects','project_analyst',values['WORK_PROJECT_DB_READ'],True),
    'work-development-read':connection('Work 项目开发库（只读）','work_development','work_composition_reader',values['WORK_COMPOSITION_READER'],True),
    'work-development':connection('Work 项目开发库（演示）','work_development','work_app_developer',values['WORK_APP_DB_PASSWORD'],False)}}
(folder/'connections.json').write_text(json.dumps(connections,ensure_ascii=False,indent=2),encoding='utf8')
print('Appliance material ready; existing credentials preserved. No platform business credentials passed to database tools.')
