import json
from work_api import Api,ROOT,sql,quote
api=Api();e=json.loads((ROOT/'.runtime/appliance/business-workspace-evidence.json').read_text('utf8'));app=e['appId'];base='/work/workspace/apps/'+app;task=None
try:
 task=api(base+'/checks',{'kind':'DATA','title':'数据表读取与复核验证','leftEntity':'customers','rightEntity':'customers','left':[],'right':[],'config':{'leftKey':'name','rightKey':'name','fields':[{'left':'contact','right':'contact','label':'联系人','type':'text'}]}})
 assert task['result']['leftCount']>=2 and task['result']['counts']['MATCH']==task['result']['leftCount'];print('PASS authorized live entity tables compared')
 saved=api(base+'/checks/'+task['id']+'/review',{'revision':1,'note':'测试：核对两份实时读取的同表快照一致。'},'PUT');assert saved['state']=='REVIEWED' and saved['reviewer_id']==api.user;print('PASS reviewer and opinion persisted')
 assert api(base+'/checks/'+task['id']+'/review',{'revision':1,'note':'重复'},'PUT',raw=True)['code']==409;print('PASS stale repeated review rejected')
 e['finalChecks']+=['Authorized live business tables compared','Review actor and opinion persisted','Stale repeated review rejected'];(ROOT/'.runtime/appliance/business-workspace-evidence.json').write_text(json.dumps(e,ensure_ascii=False,indent=2),'utf8')
finally:
 if task:
  sql('DELETE FROM work_workspace_audit WHERE app_id='+quote(app)+' AND resource_id='+quote(task['id']));sql('DELETE FROM work_workspace_check WHERE id='+quote(task['id']))
