"""Local verification/seed helpers. Credentials stay in .runtime and are never printed."""
from pathlib import Path
import json, os, subprocess, urllib.request, urllib.error

ROOT = Path(__file__).resolve().parents[1]

def sql(statement):
    command = ['docker','compose','--env-file','deploy/.env','-f','deploy/compose.yaml','exec','-T','mysql','sh','-c',
               'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql --default-character-set=utf8mb4 -N -B -uroot "$MYSQL_DATABASE"']
    result = subprocess.run(command,input=statement.encode('utf8'),capture_output=True,cwd=ROOT)
    if result.returncode: raise RuntimeError(result.stderr.decode('utf8',errors='replace'))
    return result.stdout.decode('utf8',errors='replace')

class Api:
    def __init__(self,account='admin',tenant=1):
        self.base=os.environ.get('WORK_API_URL','http://127.0.0.1:8080/admin-api')
        self.headers={'Content-Type':'application/json','tenant-id':str(tenant)}
        accounts=json.loads((ROOT/'.runtime/demo-accounts.json').read_text('utf8'))
        login=self('/system/auth/login',{k:accounts[account][k] for k in ['username','password']})
        self.headers['Authorization']='Bearer '+login['accessToken']
        self.user=login['userId']

    def __call__(self,path,data=None,method=None,raw=False,timeout=180):
        request=urllib.request.Request(self.base+path,headers=self.headers,method=method,
            data=None if data is None else json.dumps(data,ensure_ascii=False).encode('utf8'))
        try: response=urllib.request.urlopen(request,timeout=timeout)
        except urllib.error.HTTPError as error: response=error
        result=json.load(response)
        if raw:return result
        if result.get('code')!=0:raise RuntimeError(f'{path}: {result.get("code")} {result.get("msg")}')
        return result['data']

def quote(value):
    if value is None:return 'NULL'
    if isinstance(value,bool):return '1' if value else '0'
    if isinstance(value,(int,float)):return str(value)
    if isinstance(value,(dict,list)):value=json.dumps(value,ensure_ascii=False)
    return "'"+str(value).replace('\\','\\\\').replace("'","''")+"'"
