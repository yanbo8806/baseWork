"""Seed richer editable apps and fictional submissions once; preserve later edits and keys."""
import json,uuid,urllib.request
from work_api import Api,ROOT
api=Api();reviewer=Api('demo');manifest=[]
gallery=json.loads((ROOT/'app/yudao-ui-admin-vue3/src/views/work/forms/gallery.json').read_text(encoding='utf-8'))
previous=json.loads((ROOT/'.runtime/lowcode-gallery.json').read_text(encoding='utf-8')) if (ROOT/'.runtime/lowcode-gallery.json').exists() else {}
existing=api('/work/forms/apps')
samples={
 'procurement':[{'subject':'演示 · '+name,'department':dept,'contact':'演示联系人','phone':'13800000001','item':item,'quantity':qty,'unit_price':price,'shipping':ship,'delivery':'2026-12-15','urgent':urgent,'urgent_reason':'展会前完成调试','details':'虚构演示采购，用于场景验证'} for name,dept,item,qty,price,ship,urgent in [('采集网关采购','technology','边缘网关 GW-200',4,1680,180,'yes'),('车间传感器补充','operations','传感器 ST-100',6,680,80,'no'),('巡检摄像头','operations','摄像头 CAM-300',3,980,0,'no'),('展示终端配件','sales','展示支架',8,120,60,'no')]],
 'service':[{'subject':'演示 · '+name,'company':'演示工厂','contact':'场景演示员','phone':'13800000002','category':kind,'serial':'GW-DEMO-002','urgency':urgency,'symptom':name+'，请协助检查。','checks':['power','network'],'onsite':onsite,'address':'演示园区一号楼','date':'2026-12-02','email':'demo@example.invalid','note':'虚构工单，不派真实人员'} for name,kind,urgency,onsite in [('网关频繁离线','equipment','critical','yes'),('报表导出失败','software','high','no'),('设备接入咨询','consulting','normal','no'),('传感器读数异常','equipment','high','yes'),('新用户操作培训','consulting','normal','no'),('权限菜单咨询','software','normal','no')]],
 'training':[{'name':'演示学员'+str(i+1),'department':['production','quality','office'][i%3],'phone':'13800000003','email':'learner'+str(i+1)+'@example.invalid','course':['ai','quality','safety'][i%3],'mode':'onsite' if i%2 else 'online','meal':'yes','session':'am' if i%2 else 'pm','level':i%5+1,'focus':['forms','agents'] if i%2 else ['data','process'],'expectation':'希望把日常登记和复核流程做成可用网页','note':'虚构报名'} for i in range(8)]}
def public(token,body=None):
 req=urllib.request.Request('http://localhost:8080/admin-api/work/forms-public/'+token,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 result=json.load(urllib.request.urlopen(req,timeout=60));assert result['code']==0,result;return result['data']
for item in gallery:
 schema=item['schema'];schema['name']+='（场景演示）'
 app=next((a for a in existing if a['name']==schema['name']),None);created=not app
 if not app:
  if item['code']=='procurement':schema['flow']={'mode':'approval','approvers':[reviewer.user,api.user],'condition':{'enabled':True,'field':'total','operator':'gte','value':'5000'}}
  app=api('/work/forms/apps',schema)
 if not app['publishedVersion']:app=api('/work/forms/apps/'+app['id']+'/publish',{'revision':app['revision']})
 if created:
  for index,values in enumerate(samples[item['code']]):
   page=public(app['publicPath'].split('/')[-1]);result=public(app['publicPath'].split('/')[-1],{'version':page['version'],'nonce':page['nonce'],'requestKey':uuid.uuid4().hex,'answers':values})
   if index%3:
    api('/work/forms/apps/'+app['id']+'/submissions/'+result['receipt'],{'revision':0,'stage':'ACTIVE' if index%3==1 else 'DONE','note':'演示：已联系并安排后续处理' if index%3==1 else '演示：已完成核对与登记'},method='PUT')
 manifest.append({'code':item['code'],'id':app['id'],'name':app['name'],'publicPath':app['publicPath']})
(ROOT/'.runtime/lowcode-gallery.json').write_text(json.dumps({'apps':manifest},ensure_ascii=False,indent=2),encoding='utf-8')
print('Three richer applications ready; existing content preserved.')
