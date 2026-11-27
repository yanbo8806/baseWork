"""Install the compiled Work appliance offline using the existing standalone lifecycle."""
from pathlib import Path
import argparse,json,secrets,subprocess,sys,re,time,urllib.request,http.cookiejar
import manage as lifecycle
RELEASE=Path(__file__).resolve().parent
def save(path,value):path.write_text(json.dumps(value,ensure_ascii=False,indent=2),'utf8')
def compose(folder,state):return lifecycle.command(folder,state,RELEASE)
def apply_configuration(folder,state):
 secrets_file=folder/'appliance-private.json'
 values=json.loads(secrets_file.read_text('utf8')) if secrets_file.exists() else {k:secrets.token_hex(24) for k in ['projectRoot','developer','reader','biPassword','biSecret','cbPassword','exportPassword']}
 for key in ['maxkbBridge','maxkbDb','maxkbRedis','maxkbTask','maxkbAdmin','compositionReader']:values.setdefault(key,secrets.token_hex(24))
 save(secrets_file,values);tenant=state['tenantId'];source='work_customer'
 init="CREATE DATABASE IF NOT EXISTS work_projects CHARACTER SET utf8mb4; CREATE DATABASE IF NOT EXISTS work_development CHARACTER SET utf8mb4; CREATE DATABASE IF NOT EXISTS work_bi_metadata CHARACTER SET utf8mb4;"
 for user,key,db,grant in [('project_developer','developer','work_projects','ALL'),('work_app_developer','developer','work_development','ALL'),('project_analyst','reader','work_projects','SELECT,SHOW VIEW'),('work_bi','biPassword','work_bi_metadata','ALL')]:init+="CREATE USER IF NOT EXISTS '"+user+"'@'%' IDENTIFIED BY '"+values[key]+"'; GRANT "+grant+" ON "+db+".* TO '"+user+"'@'%';"
 init+="CREATE USER IF NOT EXISTS 'work_composition_reader'@'%' IDENTIFIED BY '"+values['compositionReader']+"'; GRANT SELECT,SHOW VIEW ON work_development.* TO 'work_composition_reader'@'%';"
 (folder/'appliance-init.sql').write_text(init,'utf8');save(folder/'project-reader.json',{'host':'project-db','user':'work_composition_reader','password':values['compositionReader']})
 raw=(RELEASE/'appliance/cloudbeaver-default.conf').read_text('utf8');raw=re.sub(r'(?m)^(\s*)([\w.\-]+):',lambda m:m[1]+json.dumps(m[2])+':',raw);config=json.loads(raw);config['server']['rootURI']='/workspace/database/';config['server']['serviceURI']='/api/';config['server']['productSettings']['core.localization.language']='zh';config['app'].update({'anonymousAccessEnabled':False,'supportsCustomConnections':False,'enabledAuthProviders':['local','reverseProxy'],'resourceQuotas':{'sqlMaxRunningQueries':4,'sqlResultSetRowsLimit':10000,'sqlTextPreviewMaxLength':4096},'authConfigurations':[{'id':'work-proxy','provider':'reverseProxy','displayName':'Work 平台账号','disabled':False,'parameters':{'user-header':'X-User','team-header':'X-Team','auto-user-provisioning':True,'team-delimiter':','}}]});save(folder/'cloudbeaver.conf',config)
 def connection(name,database,user,password,readonly):return {'provider':'mysql','driver':'mysql8','name':name,'configuration':{'host':'project-db','port':'3306','database':database,'url':'jdbc:mysql://project-db:3306/'+database+'?allowPublicKeyRetrieval=true&useSSL=false','user':user,'password':password},'save-password':True,'read-only':readonly}
 save(folder/'connections.json',{'folders':{},'connections':{'work-projects':connection('Work 分析快照（只读）','work_projects','project_analyst',values['reader'],True),'work-development-read':connection('Work 项目开发库（只读）','work_development','work_composition_reader',values['compositionReader'],True),'work-development':connection('Work 项目开发库','work_development','work_app_developer',values['developer'],False)}})
 (folder/'maxkb-gateway.conf').write_text('server { listen 81; server_name _; client_max_body_size 128m; resolver 127.0.0.11 valid=10s ipv6=off; location / { set $work_ai maxkb:8080; proxy_pass http://$work_ai; proxy_set_header Host $http_host; proxy_set_header X-Forwarded-Proto $scheme; proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; proxy_http_version 1.1; proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade"; proxy_read_timeout 600s; proxy_buffering off; } }','utf8')
 images=json.loads((RELEASE/'appliance/images.json').read_text('utf8'));by_source={i['source'].split('@')[0]:i['tag'] for i in images}
 mount=lambda source,target:str(source).replace(chr(92),'/')+':'+target
 bi={'WORK_BI_SECRET':values['biSecret'],'WORK_BI_DB_PASSWORD':values['biPassword'],'WORK_PROJECT_DB_READ':values['reader'],'WORK_TOOL_TENANT':str(tenant),'SUPERSET_CONFIG_PATH':'/app/pythonpath/superset_config.py','SUPERSET_APP_ROOT':'/workspace/bi'}
 services={
 'mysql':{'image':by_source['mysql:8.0'],'pull_policy':'never'},'redis':{'image':by_source['redis:6.2'],'pull_policy':'never'},
 'api':{'image':by_source['eclipse-temurin:17-jre'],'pull_policy':'never','environment':{'WORK_MAXKB_PLATFORM_PORT':str(state['port']),'WORK_MAXKB_DESIGNER_PORT':str(state.get('designerPort',state['port']+1)),'WORK_AI_PROTOCOL':'chat-completions','WORK_AI_BASE_URL':'http://model:8080/v1','WORK_AI_MODEL':'qwen3-work'},'volumes':[mount(RELEASE/'appliance/resources/fonts','/work/report-fonts:ro'),mount(folder/'project-reader.json','/work/project-reader.json:ro')]},
 'web':{'image':by_source['nginx:alpine'],'pull_policy':'never','networks':['default','edge'],'ports':[state['bind']+':'+str(state.get('designerPort',state['port']+1))+':81'],'volumes':[mount(folder/'maxkb-gateway.conf','/etc/nginx/conf.d/maxkb.conf:ro')]},
 'model':{'image':by_source['ghcr.io/ggml-org/llama.cpp:server'],'pull_policy':'never','restart':'unless-stopped','command':['-m','/models/qwen3-4b-instruct-q4km.gguf','--alias','qwen3-work','--host','0.0.0.0','--port','8080','-c','16384','-t','8','--parallel','1','--jinja','--no-warmup'],'volumes':[mount(RELEASE/'models','/models:ro')],'mem_limit':'8g'},
 'project-db':{'image':by_source['mysql:8.0'],'pull_policy':'never','restart':'unless-stopped','environment':{'MYSQL_ROOT_PASSWORD':values['projectRoot'],'TZ':'Asia/Shanghai'},'volumes':['appliance-project-data:/var/lib/mysql',mount(folder/'appliance-init.sql','/docker-entrypoint-initdb.d/01-work.sql:ro')],'mem_limit':'2g','healthcheck':{'test':['CMD-SHELL','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysqladmin ping -h 127.0.0.1 -uroot --silent'],'interval':'5s','timeout':'4s','retries':60}},
 'cloudbeaver':{'image':by_source['work-appliance-database:26.2.5'],'pull_policy':'never','restart':'unless-stopped','environment':{'CLOUDBEAVER_ROOT_URI':'/workspace/database/','CLOUDBEAVER_SERVICE_URI':'/api/','CLOUDBEAVER_CORE_LOCALIZATION':'zh','CB_SERVER_NAME':'Work 数据库管理','CB_ADMIN_NAME':'work_recovery','CB_ADMIN_PASSWORD':values['cbPassword']},'volumes':['appliance-database-workspace:/opt/cloudbeaver/workspace',mount(folder/'cloudbeaver.conf','/opt/cloudbeaver/conf/cloudbeaver.conf:ro'),mount(folder/'connections.json','/opt/cloudbeaver/conf/initial-data-sources.conf:ro')],'mem_limit':'2g'},
 'superset-init':{'image':by_source['work-appliance-superset:6.1.0'],'pull_policy':'never','environment':bi,'command':['/bin/sh','-c','superset db upgrade && superset init']},
 'superset':{'image':by_source['work-appliance-superset:6.1.0'],'pull_policy':'never','restart':'unless-stopped','environment':bi,'command':['/app/.venv/bin/gunicorn','--bind','0.0.0.0:8088','--workers','2','--threads','4','--timeout','120','superset.app:create_app()'],'volumes':[mount(RELEASE/'appliance/configuration','/work/configuration:ro')],'mem_limit':'4g'},
 'data-sync':{'image':by_source['work-appliance-superset:6.1.0'],'pull_policy':'never','restart':'unless-stopped','environment':{'WORK_EXPORT_DB_PASSWORD':values['exportPassword'],'WORK_PROJECT_DB_DEV':values['developer'],'WORK_SOURCE_DB':source,'WORK_EXPORT_HOST':'mysql'},'command':['/app/.venv/bin/python','/work/sync_data.py'],'volumes':[mount(RELEASE/'appliance/configuration','/work:ro')],'mem_limit':'512m'}
 }
 services['examples']={'image':by_source['work-maxkb-demo:2026.11.26.3'],'pull_policy':'never','entrypoint':['python','/opt/work-demo/example_server.py'],'restart':'unless-stopped','mem_limit':'128m'}
 services['maxkb']={'image':by_source['work-maxkb-demo:2026.11.26.3'],'pull_policy':'never','restart':'unless-stopped','environment':{'WORK_EDITION':'integrated','WORK_TENANT_ID':str(tenant),'WORK_PLATFORM_EXTERNAL_PORT':str(state['port']),'WORK_BRIDGE_SECRET':values['maxkbBridge'],'WORK_CALLBACK_URL':'http://api:48080/admin-api/work/ai-studio-connector','WORK_SSO_CHECK_URL':'http://api:48080/admin-api/work/ai-studio-sso/check','POSTGRES_PASSWORD':values['maxkbDb'],'MAXKB_DB_PASSWORD':values['maxkbDb'],'REDIS_PASSWORD':values['maxkbRedis'],'MAXKB_REDIS_PASSWORD':values['maxkbRedis'],'MAXKB_HMAC_SIGNED_SERIALIZER_SECRET_KEY':values['maxkbTask'],'MAXKB_SECRET_KEY':values['maxkbTask'],'MAXKB_CONFIG_TYPE':'ENV','LANGCHAIN_OPENAI_STREAM_CHUNK_TIMEOUT_S':'300','TZ':'Asia/Shanghai'},'volumes':['appliance-maxkb-data:/opt/maxkb'],'mem_limit':'6g','shm_size':'256m','healthcheck':{'test':['CMD','python','-c',"import urllib.request;urllib.request.urlopen('http://127.0.0.1:8080/work-demo/config',timeout=5)"],'interval':'15s','timeout':'8s','retries':40,'start_period':'150s'}}
 services['model']['healthcheck']={'test':['CMD','curl','-fsS','http://127.0.0.1:8080/health'],'interval':'15s','timeout':'10s','retries':40,'start_period':'180s'}
 services['data-sync']['healthcheck']={'disable':True}
 services['bi-publisher']={'image':by_source['work-appliance-superset:6.1.0'],'pull_policy':'never','restart':'unless-stopped','environment':bi,'command':['/app/.venv/bin/python','/work/configuration/reconcile_bi.py'],'volumes':[mount(RELEASE/'appliance/configuration','/work/configuration:ro')],'mem_limit':'768m','healthcheck':{'disable':True}}
 save(folder/'appliance-compose.json',{'services':services,'volumes':{'appliance-project-data':{},'appliance-database-workspace':{},'appliance-maxkb-data':{}},'networks':{'default':{'internal':True},'edge':{}}})
 cmd=compose(folder,state)
 lifecycle.sql(cmd,"CREATE OR REPLACE SQL SECURITY DEFINER VIEW work_export_project_ledger AS SELECT r.id,a.name AS application_name,r.data_json FROM work_workspace_record r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id="+str(tenant)+"; CREATE OR REPLACE SQL SECURITY DEFINER VIEW work_export_survey_summary AS SELECT a.id,a.name,a.published_version,(SELECT COUNT(*) FROM work_form_submission s WHERE s.app_id=a.id AND s.tenant_id=a.tenant_id) AS responses FROM work_form_app a WHERE a.tenant_id="+str(tenant)+"; CREATE OR REPLACE SQL SECURITY DEFINER VIEW work_export_business_records AS SELECT r.id,a.name AS application_name,r.entity_key,JSON_OBJECT('name',JSON_UNQUOTE(JSON_EXTRACT(r.data_json,'$.name')),'amount',COALESCE(JSON_EXTRACT(r.data_json,'$.amount'),JSON_EXTRACT(r.data_json,'$.budget'),0)) AS data_json,r.workflow_state,r.created_at FROM work_workspace_row r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id="+str(tenant)+"; CREATE USER IF NOT EXISTS 'work_workspace_export'@'%' IDENTIFIED BY '"+values['exportPassword']+"'; GRANT SELECT ON work_customer.work_export_project_ledger TO 'work_workspace_export'@'%'; GRANT SELECT ON work_customer.work_export_survey_summary TO 'work_workspace_export'@'%'; GRANT SELECT ON work_customer.work_export_business_records TO 'work_workspace_export'@'%';")
 import importlib.util
 spec=importlib.util.spec_from_file_location("composition_views",RELEASE/"appliance/configuration/composition_views.py");module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);lifecycle.sql(cmd,module.views(tenant,source))
 return cmd
def start_tools(folder,state):
 cmd=apply_configuration(folder,state)
 lifecycle.run(cmd+['up','-d','--no-deps','project-db','model','cloudbeaver','examples','maxkb']);lifecycle.wait_for(cmd,['project-db'],300)
 values=json.loads((folder/'appliance-private.json').read_text('utf8'));lifecycle.run(cmd+['exec','-T','project-db','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot'],input=("CREATE USER IF NOT EXISTS 'work_composition_reader'@'%' IDENTIFIED BY '"+values['compositionReader']+"';GRANT SELECT,SHOW VIEW ON work_development.* TO 'work_composition_reader'@'%';").encode())
 lifecycle.run(cmd+['run','--rm','--no-deps','superset-init'])
 lifecycle.run(cmd+['up','-d','--no-deps','superset','data-sync','bi-publisher','api']);lifecycle.wait_for(cmd,['api'],420)
 lifecycle.run(cmd+['up','-d','--no-deps','web']);lifecycle.wait_for(cmd,['web'],90)
 lifecycle.run(cmd+['exec','-T','web','nginx','-s','reload'])
 # Curated empty datasets are available even before the customer imports business data.
 lifecycle.run(cmd+['exec','-T','data-sync','/app/.venv/bin/python','-c','import sys;sys.path.insert(0,"/work");from sync_data import synchronize;synchronize()'])
 for script in ['seed_bi.py','seed_business_bi.py','seed_composition_bi.py','setup_bi_roles.py']:
  lifecycle.run(cmd+['exec','-T','superset','/app/.venv/bin/python','/work/configuration/'+script])
 lifecycle.wait_for(cmd,['maxkb'],600)
 values=json.loads((folder/'appliance-private.json').read_text('utf8'))
 seed={'adminPassword':values['maxkbAdmin'],'baseUrl':'http://model:8080/v1','model':'qwen3-work','apiKey':'work-local'}
 lifecycle.run(cmd+['exec','-T','maxkb','python','/opt/work-demo/seed.py'],input=json.dumps(seed).encode())
 lifecycle.run(cmd+['exec','-T','maxkb','python','/opt/work-demo/seed_gallery.py'])
 lifecycle.run(cmd+['exec','-T','maxkb','python','/opt/work-demo/seed_workspace.py'])
 configure_tools(folder,state)
 save(folder/'appliance-ready.json',{'tenant':state['tenantId'],'configuredAt':time.time(),'coreVersion':state['version']})
 print('Work appliance available: http://localhost:'+str(state['port'])+'/t/'+str(state['tenantId'])+'/workspace/home')
def configure_tools(folder,state):
 account=json.loads((folder/'bootstrap-admin.json').read_text('utf8'));origin='http://127.0.0.1:'+str(state['port']);jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
 def api(path,data,method=None):
  r=json.load(opener.open(urllib.request.Request(origin+'/admin-api'+path,data=json.dumps(data).encode(),headers=headers,method=method)))
  if r.get('code')!=0:raise RuntimeError('工具初始配置失败，请使用企业管理员从工作空间完成授权。')
  return r['data']
 login=api('/system/auth/login',{'username':account['username'],'password':account['password']});headers['Authorization']='Bearer '+login['accessToken'];api('/work/workspace/tool-session',{})
 values=json.loads((folder/'appliance-private.json').read_text('utf8'));api('/work/ai-studio/config',{'baseUrl':'http://maxkb:8080','key':values['maxkbBridge']},'PUT')
 def gql(query):
  r=json.load(opener.open(urllib.request.Request(origin+'/workspace/database/api/gql',data=json.dumps({'query':query}).encode(),headers={'Content-Type':'application/json'})))
  if r.get('errors'):raise RuntimeError('数据库工作台授权配置失败：'+str(r['errors'][0].get('message')))
  return r['data']
 for _ in range(30):
  try:gql('mutation {openSession(defaultLocale:"zh") {locale}}');break
  except Exception:time.sleep(2)
 else:raise RuntimeError('数据库工作台尚未就绪')
 teams={x['teamId'] for x in gql('{listTeams {teamId}}')['listTeams']}
 for team,label in [('work_developers','项目开发者'),('work_analysts','只读分析人员')]:
  if team not in teams:
   gql('{createTeam(teamId:'+json.dumps(team)+',teamName:'+json.dumps(label)+') {teamId}}')
   gql('{setSubjectPermissions(subjectId:'+json.dumps(team)+',permissions:[]) {__typename}}')
  gql('{deleteConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:["work-projects"],subjects:['+json.dumps(team)+'])}')
  connections=['work-development','work-development-read'] if team=='work_developers' else ['work-development-read']
  gql('{deleteConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:'+json.dumps(connections)+',subjects:['+json.dumps(team)+'])}')
  gql('{addConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:'+json.dumps(connections)+',subjects:['+json.dumps(team)+'])}')
 api('/system/auth/logout',{})
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['install','start','stop','status']);p.add_argument('--instance',required=True);p.add_argument('--company',default='Work 企业工作台');p.add_argument('--port',type=int,default=8180);p.add_argument('--bind',default='127.0.0.1',choices=['127.0.0.1','0.0.0.0']);args=p.parse_args()
 folder=Path(args.instance).resolve()
 if args.action=='install':
  if folder.exists():raise ValueError('客户目录已存在，拒绝覆盖；请使用 start。')
  release,manifest=lifecycle.checked_release(RELEASE)
  if not (RELEASE/'images.tar').is_file():raise ValueError('缺少离线镜像包 images.tar')
  lifecycle.run(['docker','load','-i',str(RELEASE/'images.tar')])
  if (RELEASE/'image-updates.tar').is_file():lifecycle.run(['docker','load','-i',str(RELEASE/'image-updates.tar')])
  # Restore original local tags for the core installer; all content is checked before import.
  for image in json.loads((RELEASE/'appliance/images.json').read_text('utf8')):
   installed=json.loads(subprocess.check_output(['docker','image','inspect',image['tag']]))[0]
   if installed['Id']!=image['id']:raise RuntimeError('离线镜像内容与交付清单不一致：'+image['tag'])
   lifecycle.run(['docker','tag',image['tag'],image['source'].split('@')[0]])
  core=argparse.Namespace(instance=str(folder),company=args.company,username='admin',modules='workspace,forms,bpm,ai-studio',port=args.port,bind=args.bind,public_url='http://localhost:'+str(args.port))
  lifecycle.initialize(core,release,manifest)
  folder,state=lifecycle.load_install(folder);start_tools(folder,state)
 elif args.action=='start':
  folder,state=lifecycle.load_install(folder);lifecycle.start(folder,state,RELEASE)
  if (folder/'appliance-ready.json').is_file():
   cmd=compose(folder,state);lifecycle.run(cmd+['up','-d','--no-deps','project-db','model','cloudbeaver','superset','data-sync','bi-publisher','examples','maxkb']);lifecycle.run(cmd+['exec','-T','web','nginx','-s','reload'])
  else:start_tools(folder,state)
 else:
  folder,state=lifecycle.load_install(folder);cmd=compose(folder,state);lifecycle.run(cmd+(['stop'] if args.action=='stop' else ['ps']))
if __name__=='__main__':main()
