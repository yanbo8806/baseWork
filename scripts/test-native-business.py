from work_api import Api,ROOT
import json,time
admin=Api();demo=Api('demo')
config=json.loads((ROOT/'.runtime/native-business.json').read_text('utf8'))
process=config['processes'][0]['model']['processDefinition']['id']
instance=demo('/bpm/process-instance/create',{'processDefinitionId':process,'variables':{'subject':'机房高温告警检修（演示）','location':'虚构园区机房','budget':1500,'details':'核查传感器历史、现场散热与联动灯光','expectedDate':'2026-11-02'},'startUserSelectAssignees':{}})
time.sleep(2)
tasks=admin('/bpm/task/todo-page?pageNo=1&pageSize=100')['list']
task=next(t for t in tasks if t.get('processInstanceId')==instance or t.get('processInstance',{}).get('id')==instance)
admin('/bpm/task/approve',{'id':task['id'],'reason':'演示验收：核对设备趋势与预算，批准检修计划','variables':{},'nextAssignees':{}},method='PUT')
detail=admin('/bpm/process-instance/get?id='+instance)
assert detail['status']==2,detail
stock=admin('/erp/stock-in/get?id='+str(config['stockInId']))
assert stock['status']==20,stock
quantity=admin('/erp/stock/page?pageNo=1&pageSize=20&productId='+str(config['productId']))
assert any(s.get('count',0)>=20 for s in quantity['list']),quantity
out={'approvedProcessId':instance,'stockInId':config['stockInId'],'stock':quantity['list']}
(ROOT/'.runtime/native-business-verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
print('PASS native BPM form -> task -> approval completed')
print('PASS native ERP entry approved and stock counted')
