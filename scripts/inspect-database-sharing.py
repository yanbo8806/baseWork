import http.cookiejar,json,urllib.request
from work_api import Api
api=Api();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
opener.open(urllib.request.Request(api.base+'/work/workspace/tool-session',data=b'{}',headers=api.headers)).read()
def gql(query):
 return json.load(opener.open(urllib.request.Request('http://127.0.0.1:8080/workspace/database/api/gql',data=json.dumps({'query':query}).encode(),headers={'Content-Type':'application/json'})))
gql('mutation {openSession(defaultLocale:"zh") {locale}}')
for name in []:
 r=gql('{__type(name:'+json.dumps(name)+'){fields{name args{name type{kind name ofType{kind name ofType{kind name}}}}}}}')
 for item in (r.get('data',{}).get('__type') or {}).get('fields',[]):
  if any(x in item['name'].lower() for x in ['connection','datasource','project']):print(json.dumps(item))
print(json.dumps(gql('{__type(name:"ConnectionConfig"){inputFields{name type{kind name ofType{kind name}}}}}')))
