"""Run the production Superset SQL scope mutator against joins, CTEs and derived datasets."""
import sys,base64,json
sys.path.insert(0,'/app/pythonpath')
from flask import Flask
from types import SimpleNamespace
from work_security import mutate_sql,clause,bind_scope,release_scope,scope as current_scope
from flask_login import LoginManager
app=Flask(__name__)
LoginManager(app).user_loader(lambda id:None)
scope={'tenant':1,'user':249,'apps':{'11111111-1111-1111-1111-111111111111':'OWN'},'forms':[],'admin':False}
encoded=base64.urlsafe_b64encode(json.dumps(scope).encode()).decode().rstrip('=')
with app.test_request_context(headers={'X-Work-User':'work_1_249','X-Work-Data-Scope':encoded}):
 for query in ['SELECT * FROM business_records','SELECT b.record_name FROM work_projects.business_records b','WITH x AS (SELECT * FROM business_records) SELECT * FROM x','SELECT * FROM (SELECT * FROM composition_records) x','SELECT a.id,b.id FROM composition_records a JOIN business_records b ON a.id=b.id','SELECT id FROM business_records UNION ALL SELECT id FROM composition_records']:
  result=mutate_sql(query,database=SimpleNamespace(database_name='Work 项目分析库'));assert 'owner_id = 249' in result and 'tenant_id = 1' in result,result;print('PASS filtered query',query)
 for query in ['SELECT * FROM work_bi_metadata.ab_user','DELETE FROM business_records','SELECT * FROM unknown_table']:
  try:mutate_sql(query,database=SimpleNamespace(database_name='Work 项目分析库'))
  except ValueError:print('PASS rejected unsafe query')
  else:raise AssertionError(query)
 assert clause('survey_summary')=='1=0'
 bind_scope()
 with app.test_request_context():
  assert current_scope()['user']==249
  release_scope()
 assert current_scope()['user']==249
 release_scope()
with app.test_request_context():
 try:current_scope()
 except ValueError:print('PASS nested SQL context releases scope before next request')
 else:raise AssertionError('Authorization leaked to next request')
with app.test_request_context(headers={'X-Work-User':'work_1_1','X-Work-Data-Scope':encoded}):
 try:bind_scope()
 except ValueError:print('PASS mismatched identity rejected')
 else:raise AssertionError('Forged identity accepted')
