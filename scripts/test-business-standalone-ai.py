import json,urllib.request,urllib.error,uuid,datetime
from work_api import ROOT
folder=ROOT/'.runtime/appliance/isolated-install-20261125';state=json.loads((folder/'installation.json').read_text('utf8'));account=json.loads((folder/'bootstrap-admin.json').read_text('utf8'));origin='http://127.0.0.1:'+str(state['port']);headers={'tenant-id':str(state['tenantId']),'Content-Type':'application/json'}
def api(path,data=None,method=None,raw=False):
 req=urllib.request.Request(origin+'/admin-api'+path,headers=headers,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),method=method)
 try:r=json.load(urllib.request.urlopen(req,timeout=150))
 except urllib.error.HTTPError as ex:r=json.load(ex)
 if raw:return r
 if r.get('code')!=0:raise RuntimeError(path+': '+str(r))
 return r['data']
checks=[]
def check(n,v=True):assert v,n;checks.append(n);print('PASS',n,flush=True)
login=api('/system/auth/login',{'username':account['username'],'password':account['password']});headers['Authorization']='Bearer '+login['accessToken']
bootstrap=api('/work/ai-studio/bootstrap');check('Dedicated engine configured and designer allowed',bootstrap['configured'] and bootstrap['canDesign']);check('Eight native agent applications visible',len(bootstrap['applications'])==8)
apps=api('/work/workspace/bootstrap')['apps'];app=next((a for a in apps if a['name']=='核对与资料研究（演示）'),None)
if not app:app=api('/work/workspace/apps',{'name':'核对与资料研究（演示）'})
base='/work/workspace/apps/'+app['id'];source=json.loads((ROOT/'.runtime/appliance/business-workspace-evidence.json').read_text('utf8'))
from work_api import Api
integrated=Api();existing=api(base+'/checks');ids={}
for kind,id in source['checkIds'].items():
 record=integrated('/work/workspace/apps/'+source['appId']+'/checks/'+id);old=next((x for x in existing if x['title']==record['title']),None)
 saved=api(base+'/checks/'+old['id']) if old else api(base+'/checks',{**record['snapshot'],'kind':kind,'title':record['title']});ids[kind]=saved['id'];check('Independent '+kind+' calculation',saved['result']['counts']['MATCH']==1)
kb=api(base+'/knowledge');check('Independent knowledge corpus',len(kb)>=2 and source['knowledgeId'] not in [k['id'] for k in kb]);shared=next(k['id'] for k in kb if '核对与报告' in k['name'])
check('Foreign check ID rejected',api(base+'/checks/'+source['checkIds']['FUNDS'],raw=True)['code']==403)
run=api(base+'/ai-runs?checkId='+ids['FUNDS'],{'message':'请解释资金核对中的差额、重复单号与未匹配事项，结合制度列出人工复核步骤。','requestKey':'standalone_'+uuid.uuid4().hex})
report=api(base+'/research',{'title':'离线资金核对规范报告（演示）','cutoff':datetime.date.today().isoformat(),'documents':[],'knowledgeIds':[shared],'checkId':ids['FUNDS'],'requirements':'明确为虚构演示。引用已有证据，不推断差额原因。','chapters':['核对事实与依据','差异与复核建议'],'includeAi':True,'requestKey':'standalone_report_'+uuid.uuid4().hex})
check('Independent report snapshots knowledge and business data',report['snapshot']['knowledgeMatchCount']>0)
(ROOT/'.runtime/appliance/business-standalone-evidence.json').write_text(json.dumps({'checks':checks,'appId':app['id'],'checkIds':ids,'runId':run['id'],'reportId':report['id'],'knowledgeIds':[k['id'] for k in kb]},ensure_ascii=False,indent=2),'utf8')
