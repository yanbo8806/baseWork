"""Exercise native query/mutation boundaries using isolated disposable foreign-tenant fixtures."""
from work_api import Api,sql,ROOT
import json
api=Api('demo');admin=Api();fixture=987654301;tenant=987654300
created=[];results=[]
try:
    sql(f"INSERT INTO iot_product (id,name,product_key,tenant_id) VALUES ({fixture},'Foreign fixture','work_test_foreign',{tenant});")
    created.append('iot_product')
    sql(f"INSERT INTO iot_device (id,device_name,nickname,product_id,product_key,state,tenant_id) VALUES ({fixture},'foreign_fixture','Foreign fixture',{fixture},'work_test_foreign',0,{tenant});")
    created.append('iot_device')
    sql(f"INSERT INTO ai1_agent (id,name,introduction,status,tenant_id) VALUES ({fixture},'Foreign fixture','secret-fixture',0,{tenant});")
    created.append('ai1_agent')
    sql(f"INSERT INTO ai1_session (id,agent_id,user_id,title,tenant_id) VALUES ({fixture},{fixture},{api.user},'Foreign fixture',{tenant});")
    created.append('ai1_session')
    sql(f"INSERT INTO ai1_knowledge_base (id,name,description,status,tenant_id) VALUES ({fixture},'Foreign fixture','secret-fixture',0,{tenant});")
    created.append('ai1_knowledge_base')
    for path in [f'/iot/device/get?id={fixture}',f'/iot/product/get?id={fixture}',f'/ai1/agent/get?id={fixture}',f'/ai1/knowledge/get?id={fixture}']:
        result=api(path,raw=True)
        assert result['code']!=0 or not result.get('data'),(path,result)
        results.append(path)
    for path in [f'/ai1/session/message/my-list?sessionId={fixture}',f'/iot/device/property/get-latest?deviceId={fixture}',f'/iot/device/shadow/get?deviceId={fixture}']:
        result=api(path,raw=True);assert result['code']!=0,(path,result);results.append(path)
    result=admin('/iot/device/message/send',{'deviceId':fixture,'method':'thing.property.set','params':{'brightness':1}},raw=True)
    assert result['code']!=0,result;results.append('foreign device control rejected')
    result=admin('/ai1/agent/update-status',{'id':fixture,'status':1},method='PUT',raw=True)
    assert result['code']!=0,result;results.append('foreign agent mutation rejected')
    assert sql(f'SELECT status FROM ai1_agent WHERE id={fixture} AND tenant_id={tenant}').strip()=='0'
    api.headers['tenant-id']=str(tenant)
    result=api('/ai1/agent/simple-list',raw=True)
    assert result['code']!=0,result;results.append('ordinary token cannot switch tenant')
finally:
    for table in reversed(created):sql(f'DELETE FROM {table} WHERE id={fixture} AND tenant_id={tenant};')
(ROOT/'.runtime/native-tenant-verification.json').write_text(json.dumps(results,indent=2),'utf8')
for result in results:print('PASS',result)
