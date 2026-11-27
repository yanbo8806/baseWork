from work_api import Api,ROOT
import urllib.request,urllib.error,http.cookiejar,json
admin=Api();demo=Api('demo');checks=[]
def check(name,condition):assert condition,name;checks.append(name);print('PASS',name,flush=True)
roles=admin('/system/role/page?pageNo=1&pageSize=100')['list'];role=next(r for r in roles if r['code']=='work_demo');menus=set(admin('/system/permission/list-role-menus?roleId='+str(role['id'])));menus.update([976000,976001,976002,976003,976004]);admin('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':sorted(menus)})
def grant(bi,db):admin('/work/workspace/tool-grants/'+str(demo.user),{'biRole':bi,'databaseRole':db},'PUT')
def session():
 jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar));result=json.load(opener.open(urllib.request.Request(demo.base+'/work/workspace/tool-session',data=b'{}',headers=demo.headers)));assert result.get('code')==0,result
 try:
  req=urllib.request.Request(demo.base+'/work/workspace-access',headers={'X-Work-Session':next(c.value for c in jar if c.name=='work_workspace'),'X-Work-Original-URI':'/workspace/bi/api/v1/me/'})
  response=urllib.request.urlopen(req);print('Direct gateway check',response.status,response.headers.get('X-Work-Bi-Role'))
 except urllib.error.HTTPError as e:print('Direct gateway check',e.code)
 return opener
def fetch(opener,path,data=None):
 try:
  response=opener.open(urllib.request.Request('http://127.0.0.1:8080'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'}));return response.status,json.load(response)
 except urllib.error.HTTPError as e:return e.code,{}
def gql(opener,query):
 status,data=fetch(opener,'/workspace/database/api/gql',{'query':query});return data
grant('VIEWER','ANALYST');opener=session()
status,data=fetch(opener,'/workspace/bi/api/v1/me/');print('BI identity response',status,data);check('BI viewer uses own Work identity',status==200 and data['result']['username']=='work_1_'+str(demo.user))
check('viewer cannot enumerate database credentials',fetch(opener,'/workspace/bi/api/v1/database/')[0]==403)
gql(opener,'mutation {openSession(defaultLocale:"zh") {locale}}')
data=gql(opener,'{sessionPermissions userConnections {id name}}');check('analyst has only readonly connection',not data.get('errors') and [c['id'] for c in data['data']['userConnections']]==['work-projects'])
check('database analyst is not server admin','admin' not in data['data']['sessionPermissions'])
grant('AUTHOR','DEVELOPER');opener=session();gql(opener,'mutation {openSession(defaultLocale:"zh") {locale}}');data=gql(opener,'{sessionPermissions userConnections {id name}}');check('developer can access project development connection',set(c['id'] for c in data['data']['userConnections'])=={'work-projects','work-development'} and 'admin' not in data['data']['sessionPermissions'])
check('BI author can use data source API',fetch(opener,'/workspace/bi/api/v1/database/')[0]==200)
grant('VIEWER','ANALYST');downgraded=session();gql(downgraded,'mutation {openSession(defaultLocale:"zh") {locale}}');data=gql(downgraded,'{sessionPermissions userConnections {id name}}');check('database role downgrade removes writable connection',not data.get('errors') and [c['id'] for c in data['data']['userConnections']]==['work-projects'])
check('role change revokes previous privileged cookie',fetch(opener,'/workspace/bi/api/v1/database/')[0]==401)
grant('NONE','NONE');check('revoked BI cookie fails at gateway',fetch(opener,'/workspace/bi/api/v1/me/')[0]==401);check('revoked database cookie fails at gateway',fetch(opener,'/workspace/database/api/gql',{'query':'{sessionPermissions}'})[0]==401)
(ROOT/'.runtime/appliance/tools-permission-verification.json').write_text(json.dumps({'checks':checks},ensure_ascii=False,indent=2),'utf8')
