import json,uuid
from work_api import ROOT
from composition_api import client
api,edition=client();m=json.loads((ROOT/('.runtime/appliance/composition-demo'+edition+'.json')).read_text('utf8'));base='/work/workspace/apps/'+m['appId'];run=api(base+'/data-ai-runs?datasetId='+m['datasetId'],{'message':'按可见的人员职级分布，简要描述各职级人数，说明统计范围。不要推断人员个人表现。','requestKey':'dataset_'+uuid.uuid4().hex});(ROOT/('.runtime/appliance/composition-data-ai'+edition+'.json')).write_text(json.dumps({'appId':m['appId'],'runId':run['id']},ensure_ascii=False,indent=2),'utf8');print('Dataset AI run queued',run['id'])

