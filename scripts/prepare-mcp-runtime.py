"""Create deployment-only encryption/runtime keys once; never print the generated secrets."""
from work_api import ROOT
import base64,os,secrets
path=ROOT/'deploy/.env'
text=path.read_text('utf8')
existing=dict(line.split('=',1) for line in text.splitlines() if '=' in line and not line.startswith('#'))
defaults={'WORK_CONNECTOR_MASTER_KEY':base64.b64encode(secrets.token_bytes(32)).decode(),
          'WORK_TIME_MCP_TOKEN':secrets.token_urlsafe(32)}
for key,value in defaults.items():
    if key not in existing:text=text.rstrip()+'\n'+key+'='+value+'\n'
path.write_text(text,'utf8',newline='\n')
print('MCP runtime keys initialized; existing keys retained')
