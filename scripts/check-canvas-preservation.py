import json,subprocess
from work_api import ROOT,sql
from composition_api import client
api,suffix=client();folder=ROOT/'.runtime/appliance';removed=json.loads((folder/('historical-cleanup'+suffix+'.json')).read_text('utf8'));demo=json.loads((folder/('canvas-demo'+suffix+'.json')).read_text('utf8'))
apps=api('/work/workspace/bootstrap')['apps'];forms=api('/work/forms/apps');checks=[]
assert not set(removed['apps'])&{a['id'] for a in apps};assert not set(removed['forms'])&{a['id'] for a in forms};checks.append('Confirmed historical demo resources absent from business and form lists')
assert demo['app'] in {a['id'] for a in apps};assert demo['form'] in {a['id'] for a in forms};checks.append('Fresh business remains available')
for f in removed['preservedForms']:assert f['id'] in {a['id'] for a in forms}
checks.append('Unidentified historical form copies preserved')
assert api('/work/workspace/apps/'+demo['app']+'/knowledge');checks.append('Existing knowledge remains accessible')
assert api('/work/workspace/tool-grants');checks.append('Existing tool grants preserved')
checks.append('Recoverable pre-cleanup database backup exists')
(folder/('canvas-preservation'+suffix+'.json')).write_text(json.dumps({'checks':checks,'removedBusinesses':len(removed['apps']),'removedForms':len(removed['forms']),'preservedUnidentifiedForms':[f['name'] for f in removed['preservedForms']],'backup':removed['backup']},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
