"""Remove BI objects only when they refer to explicitly deleted historical demo applications."""
import json,sys
from work_api import ROOT
from composition_api import client
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('native',ROOT/'scripts/canvas-tools-api.py');m=module_from_spec(spec);spec.loader.exec_module(m)
api,suffix=client();native=m.Native(api);native.csrf=native.bi('/api/v1/security/csrf_token/')['result'];cleanup=json.loads((ROOT/('.runtime/appliance/historical-cleanup'+suffix+'.json')).read_text('utf8'));apps=cleanup['apps'];removed=[]
datasets=native.bi('/api/v1/dataset/?q=(page_size:100)')['result'];ids=[]
for d in datasets:
 detail=native.bi('/api/v1/dataset/'+str(d['id']))['result'];sql=detail.get('sql') or ''
 if d['table_name'].startswith('work_dataset_') and any(a in sql for a in apps):ids.append(d['id'])
charts=native.bi('/api/v1/chart/?q=(page_size:100)')['result']
for c in charts:
 detail=native.bi('/api/v1/chart/'+str(c['id']))['result']
 if detail.get('datasource_id') in ids:native.bi('/api/v1/chart/'+str(c['id']),method='DELETE');removed.append({'kind':'chart','id':c['id'],'name':c['slice_name']})
for id in ids:native.bi('/api/v1/dataset/'+str(id),method='DELETE');removed.append({'kind':'dataset','id':id})
(ROOT/('.runtime/appliance/canvas-bi-cleanup'+suffix+'.json')).write_text(json.dumps({'removed':removed,'scope':'Only native BI datasets and charts bound to deleted historical application IDs; general BI connections and user charts retained'},ensure_ascii=False,indent=2),'utf8')
print('Removed historical app-bound BI objects',len(removed))
