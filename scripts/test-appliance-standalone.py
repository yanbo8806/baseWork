from pathlib import Path
import urllib.request,urllib.error,json,uuid,http.cookiejar,subprocess
from work_api import ROOT
folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));account=json.loads((folder/'bootstrap-admin.json').read_text('utf8'));origin='http://127.0.0.1:'+str(state['port']);headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])};jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));checks=[]
def check(n,c):assert c,n;checks.append(n);print('PASS',n,flush=True)
def api(path,data=None,method=None,raw=False):
 req=urllib.request.Request(origin+'/admin-api'+path,headers=headers,data=None if data is None else json.dumps(data).encode(),method=method)
 try:response=opener.open(req,timeout=90)
 except urllib.error.HTTPError as e:response=e
 r=json.load(response)
 if raw:return r
 if r.get('code')!=0:raise RuntimeError(path+': '+str(r))
 return r['data']
login=api('/system/auth/login',{'username':account['username'],'password':account['password']});headers['Authorization']='Bearer '+login['accessToken'];bootstrap=api('/work/workspace/bootstrap');check('new enterprise admin can manage professional tools',bootstrap['canManageTools'] and bootstrap['toolRoles']['bi']=='ADMIN');check('independent enterprise contains no SaaS applications',not bootstrap['apps'])
app=api('/work/workspace/apps',{'name':'离线设备维护申请'});base='/work/workspace/apps/'+app['id'];definition={'entities':[{'key':'requests','name':'维护申请','fields':[{'key':'name','label':'设备事项','type':'text','required':True},{'key':'amount','label':'预算','type':'number','min':0,'required':True}],'approval':{'enabled':True,'approvers':[login['userId']]}}],'pages':[]}
model=api(base+'/model',{'revision':0,'definition':definition},'PUT');api(base+'/model/publish',{'revision':model['revision']});row=api(base+'/entities/requests/rows',{'name':'离线产线巡检','amount':1600});submitted=api(base+'/entities/requests/rows/'+row['id']+'/submit',{'revision':row['revision']});check('native approval works in a clean enterprise database',submitted['workflow_state']=='PENDING' and bool(submitted.get('process_id')))
task=next(t for t in api('/work/workspace/inbox') if t['id']==row['id']);api('/work/workspace/inbox/'+task['taskId'],{'approve':True,'reason':'离线环境核验通过'});check('clean enterprise approval reaches completed state',api(base+'/entities/requests/rows')['items'][0]['workflow_state']=='APPROVED')
check('standalone rejects tenant administration',api('/system/tenant/page?pageNo=1&pageSize=10',raw=True)['code']==403)
api('/work/workspace/tool-session',{})
bi=json.load(opener.open(origin+'/workspace/bi/api/v1/me/'));check('BI identity uses standalone tenant',bi['result']['username']=='work_'+str(state['tenantId'])+'_'+str(login['userId']))
def gql(q):
 return json.load(opener.open(urllib.request.Request(origin+'/workspace/database/api/gql',data=json.dumps({'query':q}).encode(),headers={'Content-Type':'application/json'})))
gql('mutation {openSession(defaultLocale:"zh") {locale}}');connections=gql('{userConnections {id name}}');check('database connections available offline',not connections.get('errors') and len(connections['data']['userConnections'])==2)
network=state['project']+'_default';details=json.loads(subprocess.check_output(['docker','network','inspect',network]))[0];check('standalone network is internal with no internet route',details['Internal'] is True)
result={'checks':checks,'instance':str(folder),'port':state['port'],'tenant':state['tenantId'],'appId':app['id'],'network':network,'networkInternal':True};(ROOT/'.runtime/appliance/standalone-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
