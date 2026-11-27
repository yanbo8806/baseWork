"""Read-only verification that delivered API payloads come from each product's typed SQL rows."""
import json
from pathlib import Path
from screen_data_qa import sql,rows,quote

ROOT=Path(__file__).resolve().parents[1]
definitions=json.loads((ROOT/'extensions/screen-kit/safety-products.json').read_text('utf8'))
result=[]
for target in ['saas','standalone']:
 for product in ['fire','geology']:
  receipt=json.loads((ROOT/'.runtime/safety-screens'/f'{target}-{product}.json').read_text('utf8'))
  where=' WHERE tenant_id='+str(receipt['tenantId'])+' AND product='+quote(product+'-v1')+' AND instance_id='+quote(receipt['id'])
  parent=rows(target,'work_screen_instance',['payload','revision','data_kind'],' WHERE id='+quote(receipt['id']))[0]
  payload=parent['payload'];payload=json.loads(payload) if isinstance(payload,str) else payload
  metrics={r['metric_key']:r['numeric_value'] for r in rows(target,'work_screen_metric',['metric_key','numeric_value'],where)}
  assert metrics==payload['metrics']
  points=rows(target,'work_screen_chart_point',['chart_key','point_label','numeric_value'],where,' ORDER BY chart_key,sort_order')
  for key,data in payload['charts'].items():assert [{'label':p['point_label'],'value':p['numeric_value']} for p in points if p['chart_key']==key]==data
  counts={}
  for collection in definitions['collections']:
   values=rows(target,collection['table'],[field['column'] for field in collection['fields']],where,' ORDER BY sort_order')
   data=[{field['key']:value[field['column']] for field in collection['fields']} for value in values]
   assert data==payload[collection['key']],collection['key']+' content mismatch'
   counts[collection['key']]=len(data)
  assert parent['revision']==1 and parent['data_kind']=='demo','Delivered demo unexpectedly modified'
  result.append({'target':target,'product':product,'revision':parent['revision'],'rows':counts,'metrics':len(metrics),'chartPoints':len(points)})
  print('PASS',target,product,counts)
(ROOT/'.runtime/safety-screens/qa/database.json').write_text(json.dumps({'verified':result},indent=2),'utf8')
