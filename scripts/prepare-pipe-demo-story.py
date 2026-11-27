"""Add human-readable, explicitly synthetic business stories only to the dedicated local pipe QA installation."""
import json,urllib.request,importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];FOLDER=ROOT/'.runtime/pipe-erp';state=json.loads((FOLDER/'instance/installation.json').read_text('utf8'));assert state['company']=='管材ERP验收企业' and state['port']==8190
account=json.loads((FOLDER/'instance/bootstrap-admin.json').read_text('utf8'));BASE='http://127.0.0.1:8190/admin-api';headers={'Content-Type':'application/json','tenant-id':str(state['tenantId'])}
def call(path,data=None):
 result=json.load(urllib.request.urlopen(urllib.request.Request(BASE+path,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),headers=headers),timeout=90))
 if result.get('code')!=0:raise RuntimeError(str(result.get('msg')))
 return result['data']
token=call('/system/auth/login',{k:account[k] for k in ('username','password')});headers['Authorization']='Bearer '+token['accessToken'];prefix='/work/pipe/advanced/'
documents=[('PE管材质量异常处置','质量制度','ALL','1. 抽检发现壁厚偏差，先标记并隔离本批产品。2. 记录生产设备、班组、原料供应商批次与异常照片。3. 班长核对挤出参数，质检复检后记录处置。4. 合格量与不合格量相加应等于报产总量。5. 库管审核与管家婆回执分别确认。此为演示内容，现场标准由客户确认。'),('挤出机巡检与检修','设备作业','ALL','巡检先查看温度、运行状态与备件库存。超温或故障时记录异常，通知班长并创建维修任务。设备检修前必须停机、断电、挂牌，确认没有残余能量后再开展作业。修复后记录处理结果及耗用备件，由责任人确认。以上为演示流程，实际安全规范以企业批准文件为准。'),('客户回访与样品安排','销售服务','SALES','拜访后当天登记客户需求、型号、数量和时间，明确下一步动作。语音转写须核对产品规格、数字和姓名。客户重名必须人工选择档案，设置下次联系时间，系统保留提醒。微信转存须由用户主动选择文字并核对后存档。此为演示规范。')]
existing=call(prefix+'knowledge')
for title,category,audience,content in documents:
 if any(r['title']==title+'（演示）' and r['status']=='PUBLISHED' for r in existing):continue
 doc=call(prefix+'knowledge',{'title':title+'（演示）','version':'演示1.0','category':category,'audience':audience,'content':content});call(prefix+'knowledge/'+doc+'/publish',{'revision':1})
spec=importlib.util.spec_from_file_location('manage',ROOT/'scripts/manage-standalone.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);folder,current=m.load_install(FOLDER/'instance');cmd=m.command(folder,current,Path(current['release']));sql=lambda v:m.sql(cmd,v);q=m.quoted
for index in range(1,19):
 code='PIPE-DEMO-'+str(index).zfill(2)
 if sql('SELECT COUNT(*) FROM mes_dv_machinery WHERE tenant_id='+str(state['tenantId'])+' AND code='+q(code))=='0':sql('INSERT INTO mes_dv_machinery(name,code,status,tenant_id) VALUES('+q('演示生产线 '+str(index).zfill(2))+','+q(code)+',1,'+str(state['tenantId'])+')')
print('Published 3 named demonstration documents and ensured 18 explicitly labelled demonstration production lines; no client records touched.')
