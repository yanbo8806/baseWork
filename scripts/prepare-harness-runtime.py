"""Keep integration credentials local; do not print them or place them in source."""
from work_api import ROOT
import secrets,sys
path=ROOT/'deploy/.env'
text=path.read_text('utf8')
values=dict(line.split('=',1) for line in text.splitlines() if '=' in line and not line.lstrip().startswith('#'))
key='WORK_HARNESS_TOKEN'
if not values.get(key):
    values[key]=secrets.token_urlsafe(32)
    text=text.rstrip()+'\n'+key+'='+values[key]+'\n'
    path.write_text(text,'utf8',newline='\n')
runtime=ROOT/'.runtime/harness'
runtime.mkdir(exist_ok=True)
if '--probe' in sys.argv:
    env={'WORK_DSH_MODEL_URL':values.get('WORK_AI_BASE_URL',''),'WORK_DSH_MODEL':values.get('WORK_AI_MODEL','deepseek-v4-flash'),
         'WORK_DSH_MODEL_TOKEN':values.get('WORK_AI_API_KEY',''),'WORK_HARNESS_TOKEN':values[key]}
    (runtime/'probe.env').write_text(''.join(k+'='+v+'\n' for k,v in env.items()),'utf8')
print('Harness local runtime prepared; provider credentials retained')
