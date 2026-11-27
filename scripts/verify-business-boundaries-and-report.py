import json,uuid,urllib.request,re
from work_api import Api,ROOT,sql,quote
api=Api();demo=Api('demo');e=json.loads((ROOT/'.runtime/appliance/business-workspace-evidence.json').read_text('utf8'));checks=[]
def check(n,v):assert v,n;checks.append(n);print('PASS',n,flush=True)
def denied(path,data=None,method=None):return demo(path,data,method,raw=True)['code']!=0
app=api('/work/workspace/apps',{'name':'核对权限验证临时应用'});base='/work/workspace/apps/'+app['id']
try:
 payload={'kind':'DATA','title':'权限验证','left':[{'id':'a','name':'甲'}],'right':[{'id':'a','name':'乙'}],'config':{'fields':[{'left':'name','right':'name','type':'text'}]}}
 task=api(base+'/checks',payload);check('Unassigned member cannot read check',denied(base+'/checks/'+task['id']));check('Cannot inject another application into AI context',denied(base+'/ai-runs?checkId='+task['id'],{'message':'分析','requestKey':'boundary_'+uuid.uuid4().hex}))
 api(base+'/members/'+str(demo.user),{'role':'VIEWER','rowScope':'ALL'},'PUT');check('Viewer can read authorized differences',demo(base+'/checks/'+task['id'])['result']['counts']['DIFFERENT']==1);check('Viewer cannot create or review check',denied(base+'/checks',payload) and denied(base+'/checks/'+task['id']+'/review',{'revision':1,'note':'越权'},'PUT'))
 api(base+'/members/'+str(demo.user),{'role':'EDITOR','rowScope':'OWN'},'PUT');check('Own-row member cannot read another owner check',denied(base+'/checks/'+task['id']));api(base+'/members/'+str(demo.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');check('Revocation removes check visibility',denied(base+'/checks'))
 check('Other user cannot read AI result',denied('/work/ai-studio/runs/'+e['runId']))
 ai=api('/work/ai-studio/runs/'+e['runId']);check('Actual native workflow succeeded with business callback',ai['status']=='SUCCEEDED' and bool(ai['connectorCalledAt']) and len(ai['result']['citations'])>=1 and all(str(s['status'])=='200' for s in ai['result']['steps']))
 report=api('/work/workspace/reports/'+e['reportId']);check('Multi-source report completed',report['status']=='COMPLETED')
 if report['review']['revision']==1 and report['review']['state']=='DRAFT':
  text=report['result']['interpretation'].replace('发现三项差异','发现四项待核对事项').replace('数据来源为F002至F005单据，截止时间2026-11-22','差异涉及F002至F005单据，资料截止日期为'+report['snapshot']['cutoff'])
  api('/work/workspace/reports/'+report['id']+'/review',{'action':'SAVE','revision':1,'text':text,'note':'演示草稿校对：按确定性快照修正差异项数量及截止日期，保留待人工复核状态。'},'PUT');report=api('/work/workspace/reports/'+report['id'])
 body=report['result']['interpretation'];check('Requested chapters and valid citation identifiers',all(ch in body for ch in report['snapshot']['chapters']) and set(re.findall(r'\[(S\d+)\]',body))<={s['citation'] for s in report['snapshot']['sources']})
 folder=ROOT/'.runtime/appliance/business-report-review';folder.mkdir(exist_ok=True)
 for format in ['docx','pdf']:
  data=urllib.request.urlopen(urllib.request.Request(api.base+'/work/workspace/reports/'+report['id']+'/export?format='+format,headers=api.headers)).read();(folder/('business-report.'+format)).write_bytes(data);check(format+' export generated',len(data)>4000)
 (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');e['finalChecks']=checks;(ROOT/'.runtime/appliance/business-workspace-evidence.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8')
finally:
 for table in ['work_workspace_check','work_workspace_member','work_workspace_audit','work_workspace_model','work_workspace_release','work_workspace_document']:
  sql('DELETE FROM '+table+' WHERE app_id='+quote(app['id']))
 sql('DELETE FROM work_workspace_app WHERE id='+quote(app['id']))
