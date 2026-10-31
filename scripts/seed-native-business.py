"""Demonstrate existing BPM and ERP with self-authored forms/processes and fictional stock."""
from work_api import Api,ROOT
from datetime import datetime
import json
api=Api();accounts=json.loads((ROOT/'.runtime/demo-accounts.json').read_text('utf8'))
demo_user=accounts['demo'].get('userId',api.user)
category='work_demo_operations'
categories=api('/bpm/category/simple-list')
if not any(c.get('code')==category for c in categories):
    api('/bpm/category/create',{'name':'企业运营演示','code':category,'status':0,'sort':1,'description':'自编演示流程'})
definitions=[]
for key,name in [('work_device_service','设备检修申请'),('work_travel','差旅申请'),('work_purchase','园区物资采购申请')]:
    forms=api('/bpm/form/simple-list');form=next((f for f in forms if f['name']==name+'（演示）'),None)
    fields=[{'type':'input','field':'subject','title':'申请事项','value':'','$required':True,'props':{'placeholder':'填写本次申请事项'}},
            {'type':'input','field':'location','title':'关联客户 / 地点','value':''},
            {'type':'inputNumber','field':'budget','title':'预算金额（元）','value':0,'props':{'min':0,'precision':2}},
            {'type':'input','field':'details','title':'情况说明','value':'','props':{'type':'textarea','rows':4}},
            {'type':'datePicker','field':'expectedDate','title':'计划日期','props':{'valueFormat':'YYYY-MM-DD'}}]
    fid=form['id'] if form else api('/bpm/form/create',{'name':name+'（演示）','status':0,'remark':'自主配置，可在原生表单设计器编辑',
        'conf':json.dumps({'form':{'labelPosition':'top','labelWidth':'110px'},'submitBtn':False,'resetBtn':False}),
        'fields':[json.dumps(f,ensure_ascii=False) for f in fields]})
    models=api('/bpm/model/list');model=next((m for m in models if m['key']==key),None)
    xml=f'''<?xml version="1.0" encoding="UTF-8"?>
<definitions xmlns="http://www.omg.org/spec/BPMN/20100524/MODEL" xmlns:flowable="http://flowable.org/bpmn"
 xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI" xmlns:dc="http://www.omg.org/spec/DD/20100524/DC" xmlns:di="http://www.omg.org/spec/DD/20100524/DI" targetNamespace="https://work.example.invalid/bpm">
 <process id="{key}" name="{name}（演示）" isExecutable="true">
  <startEvent id="start" name="发起申请"/><sequenceFlow id="flow1" sourceRef="start" targetRef="review"/>
  <userTask id="review" name="负责人审核"><extensionElements><flowable:candidateStrategy>30</flowable:candidateStrategy><flowable:candidateParam>1</flowable:candidateParam></extensionElements></userTask>
  <sequenceFlow id="flow2" sourceRef="review" targetRef="end"/><endEvent id="end" name="办理完成"/>
 </process>
 <bpmndi:BPMNDiagram id="diagram"><bpmndi:BPMNPlane id="plane" bpmnElement="{key}">
  <bpmndi:BPMNShape id="start_di" bpmnElement="start"><dc:Bounds x="100" y="130" width="36" height="36"/></bpmndi:BPMNShape>
  <bpmndi:BPMNShape id="review_di" bpmnElement="review"><dc:Bounds x="215" y="108" width="120" height="80"/></bpmndi:BPMNShape>
  <bpmndi:BPMNShape id="end_di" bpmnElement="end"><dc:Bounds x="420" y="130" width="36" height="36"/></bpmndi:BPMNShape>
  <bpmndi:BPMNEdge id="flow1_di" bpmnElement="flow1"><di:waypoint x="136" y="148"/><di:waypoint x="215" y="148"/></bpmndi:BPMNEdge>
  <bpmndi:BPMNEdge id="flow2_di" bpmnElement="flow2"><di:waypoint x="335" y="148"/><di:waypoint x="420" y="148"/></bpmndi:BPMNEdge>
 </bpmndi:BPMNPlane></bpmndi:BPMNDiagram>
</definitions>'''
    data={'key':key,'name':name+'（演示）','category':category,'type':10,'formType':10,'formId':fid,'visible':True,'managerUserIds':[1],
        'startUserIds':[],'startDeptIds':[],'autoApprovalType':0,'allowCancelRunningProcess':True,'allowWithdrawTask':True,'bpmnXml':xml,
        'description':'Work 自编配置：申请人填写表单，演示管理员审核。','titleSetting':{'enable':False},'summarySetting':{'enable':False},'printTemplateSetting':{'enable':False}}
    mid=model['id'] if model else api('/bpm/model/create',data)
    if not model or not model.get('processDefinition'):
        api('/bpm/model/deploy?id='+mid,{},'POST')
    model=next(m for m in api('/bpm/model/list') if m['id']==mid)
    definitions.append({'key':key,'modelId':mid,'formId':fid,'model':model})
    print('Configured native BPM',name,flush=True)

suppliers=api('/erp/supplier/simple-list');supplier=next((s for s in suppliers if s['name']=='园区设备供应商（演示）'),None)
sid=supplier['id'] if supplier else api('/erp/supplier/create',{'name':'园区设备供应商（演示）','contact':'演示供货代表','email':'supplier@example.invalid','status':0,'sort':1,'remark':'虚构供应商，无实际采购承诺'})
products=api('/erp/product/page?pageNo=1&pageSize=100')['list'];product=next((p for p in products if p.get('barCode')=='WORK-SENSOR-001'),None)
pid=product['id'] if product else api('/erp/product/create',{'name':'园区环境传感器（演示）','barCode':'WORK-SENSOR-001','categoryId':10001,'unitId':10001,'status':0,'standard':'虚拟演示型号','salePrice':650,'purchasePrice':450,'minPrice':500,'remark':'用于库存演示的实体设备样品'})
stock=api('/erp/stock-in/page?pageNo=1&pageSize=100')['list'];entry=next((x for x in stock if x.get('remark')=='Work 原生仓储首批演示入库'),None)
iid=entry['id'] if entry else api('/erp/stock-in/create',{'supplierId':sid,'inTime':datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'remark':'Work 原生仓储首批演示入库','items':[{'warehouseId':10001,'productId':pid,'productPrice':450,'count':20,'remark':'虚构入库'}]})
if not entry:api(f'/erp/stock-in/update-status?id={iid}&status=20',method='PUT')
(ROOT/'.runtime/native-business.json').write_text(json.dumps({'processes':definitions,'supplierId':sid,'productId':pid,'stockInId':iid},ensure_ascii=False,indent=2),'utf8')
print('Native business forms, approval templates and approved stock entry ready',flush=True)
