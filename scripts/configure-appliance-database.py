"""Assign curated connections to Work development/analysis teams through the official API."""
from work_api import Api
import urllib.request,http.cookiejar,json
api=Api();jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
opener.open(urllib.request.Request(api.base+'/work/workspace/tool-session',data=b'{}',headers=api.headers)).read()
def gql(query):
    result=json.load(opener.open(urllib.request.Request('http://127.0.0.1:8080/workspace/database/api/gql',data=json.dumps({'query':query},ensure_ascii=False).encode('utf8'),headers={'Content-Type':'application/json'})))
    if result.get('errors'):raise RuntimeError(json.dumps(result['errors'],ensure_ascii=False))
    return result['data']
gql('mutation {openSession(defaultLocale:"zh") {locale}}')
teams={x['teamId'] for x in gql('{listTeams {teamId}}')['listTeams']}
for key,name in [('work_developers','项目开发者'),('work_analysts','只读分析人员')]:
    if key not in teams:
        gql('{createTeam(teamId:'+json.dumps(key)+',teamName:'+json.dumps(name)+',description:"由 Work 平台分配访问权限") {teamId}}')
        gql('{setSubjectPermissions(subjectId:'+json.dumps(key)+',permissions:[]) {__typename}}')
    gql('{deleteConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:["work-projects"],subjects:['+json.dumps(key)+'])}')
    connections=['work-development','work-development-read'] if key=='work_developers' else ['work-development-read']
    gql('{deleteConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:'+json.dumps(connections)+',subjects:['+json.dumps(key)+'])}')
    gql('{addConnectionsAccess(projectId:"g_GlobalConfiguration",connectionIds:'+json.dumps(connections)+',subjects:['+json.dumps(key)+'])}')
print('Work database teams configured; only developers can access the writable development connection.')
