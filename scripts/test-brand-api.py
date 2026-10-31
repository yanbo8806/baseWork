from pathlib import Path
import json
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
BASE = "http://localhost:8080"
session=json.loads((ROOT/".runtime/work-session.json").read_text("utf8"))
headers={"tenant-id":"1","Authorization":"Bearer "+session["accessToken"],"Content-Type":"application/json"}


def api(path,data=None,method=None,expected=0,custom_headers=None):
    req=urllib.request.Request(BASE+path,headers=custom_headers or headers,method=method,
          data=None if data is None else json.dumps(data,ensure_ascii=False).encode("utf8"))
    try: response=urllib.request.urlopen(req,timeout=30)
    except urllib.error.HTTPError as e: response=e
    result=json.load(response)
    assert result['code']==expected,(path,result['code'],result.get('msg'))
    return result['data']


original=api('/admin-api/work/brand/public')
presets=api('/admin-api/work/brand/presets')
sample=next(p for p in presets if p['id']=='aurora')
changed=api('/admin-api/work/brand',{**sample,'revision':original['revision']},'PUT')
public=json.load(urllib.request.urlopen(BASE+'/branding/current.json'))
assert public['revision']==changed['revision'] and public['name']==sample['name']
print('PASS public brand remains readable after container save',flush=True)
api('/admin-api/work/brand',original,'PUT',expected=409)
print('PASS stale revision conflict',flush=True)
api('/admin-api/work/brand',{**changed,'logoUrl':'javascript:alert(1)'},'PUT',expected=400)
print('PASS unsafe image URL rejected',flush=True)
demo=json.loads((ROOT/'.runtime/demo-session.json').read_text('utf8'))
api('/admin-api/work/brand',changed,'PUT',expected=403,
    custom_headers={**headers,'Authorization':'Bearer '+demo['accessToken']})
print('PASS business role cannot change deployment branding',flush=True)
restored=api('/admin-api/work/brand',{**original,'revision':changed['revision']},'PUT')
public=json.load(urllib.request.urlopen(BASE+'/branding/current.json'))
assert public['revision']==restored['revision'] and public['name']==original['name']
print('PASS original brand restored and readable',flush=True)
