"""Native BI and database APIs through the current user's authenticated Work gateway."""
import json,http.cookiejar,urllib.request,urllib.error
class Native:
 def __init__(self,api):
  self.origin=api.base.removesuffix('/admin-api');self.jar=http.cookiejar.CookieJar();self.open=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar));self.csrf=None
  r=json.load(self.open.open(urllib.request.Request(api.base+'/work/workspace/tool-session',headers=api.headers,data=b'{}')));assert r['code']==0
 def request(self,path,data=None,method=None):
  h={'Content-Type':'application/json'}
  if self.csrf:h['X-CSRFToken']=self.csrf
  req=urllib.request.Request(self.origin+path,headers=h,data=None if data is None else json.dumps(data,ensure_ascii=False).encode(),method=method)
  try:r=self.open.open(req,timeout=90)
  except urllib.error.HTTPError as e:raise RuntimeError(str(e.code)+' '+e.read().decode('utf8','replace')[:500])
  return json.load(r)
 def bi(self,path,data=None,method=None):return self.request('/workspace/bi'+path,data,method)
 def gql(self,query):
  r=self.request('/workspace/database/api/gql',{'query':query})
  if r.get('errors'):raise RuntimeError(json.dumps(r['errors'],ensure_ascii=False))
  return r['data']
