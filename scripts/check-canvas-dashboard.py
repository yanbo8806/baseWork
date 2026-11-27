import json,importlib.util
from work_api import ROOT
from composition_api import client
a,suffix=client();s=json.loads((ROOT/('.runtime/appliance/canvas-demo'+suffix+'.json')).read_text('utf8'));spec=importlib.util.spec_from_file_location('native',ROOT/'scripts/canvas-tools-api.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);n=m.Native(a);n.csrf=n.bi('/api/v1/security/csrf_token/')['result']
d=n.bi('/api/v1/dashboard/'+str(s['dashboard']))['result'];charts=n.bi('/api/v1/dashboard/'+str(s['dashboard'])+'/charts')['result'];print(json.dumps({'dashboard':d['dashboard_title'],'charts':[c.get('id') for c in charts],'chartDashboardIds':n.bi('/api/v1/chart/'+str(s['chart']))['result'].get('dashboards')},ensure_ascii=False))
if s['chart'] not in [c.get('id') for c in charts]:
 n.bi('/api/v1/chart/'+str(s['chart']),{'dashboards':[s['dashboard']]},'PUT');charts=n.bi('/api/v1/dashboard/'+str(s['dashboard'])+'/charts')['result'];assert s['chart'] in [c.get('id') for c in charts];print('Linked native chart to its published dashboard')
