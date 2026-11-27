"""Create a resumable new demo order while preserving earlier recordings and all existing business data."""
from pathlib import Path
import importlib.util,json,uuid,datetime
spec=importlib.util.spec_from_file_location('c',Path(__file__).with_name('pipe-customer-client.py'));c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c);a=c.admin()
out=c.ROOT/'.runtime/pipe-erp/round2';out.mkdir(exist_ok=True);file=out/'scenario.json'
if file.exists():
 print('Existing round-two scenario retained; no duplicate business created.')
else:
 scenario=json.loads((c.ROOT/'.runtime/pipe-erp/video/scenario.json').read_text('utf8'));boot=a.pipe('bootstrap');customer=next(x for x in boot['customers'] if '演示' in x['name'] and '华东市政' in x['name'])
 order=a.pipe('orders',{'customerId':customer['id'],'requestKey':'round2-'+uuid.uuid4().hex,'remark':'第二轮演示：客户分批提货','items':[{'productId':scenario['products']['pipe'],'quantity':500,'unitPrice':20,'taxPercent':13}]});a.pipe('orders/'+str(order)+'/approve',{});line=next(x for x in a.pipe('orders') if x['orderId']==order);scenario['orderId']=order;scenario['orderNo']=line['orderNo'];scenario['customerId']=customer['id'];scenario['purpose']='pipe-video-qa';scenario['recordingRound']='requirements-round-two'
 start=datetime.datetime.now()+datetime.timedelta(days=1);schedule=a.pipe('advanced/schedules',{'teamId':scenario['teamId'],'startsAt':start.strftime('%Y-%m-%d 08:00:00'),'horizonDays':7,'items':[{'orderItemId':line['id'],'quantity':80,'dueDate':(start+datetime.timedelta(days=6)).strftime('%Y-%m-%d')}]});scenario['scheduleId']=schedule
 file.write_text(json.dumps(scenario,ensure_ascii=False,indent=2),'utf8');print('New order and auxiliary schedule prepared for round two; original scenario kept.')
