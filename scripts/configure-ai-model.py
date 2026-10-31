"""Bind the existing Work experts to a configured native provider, without embedding secrets in source."""
from work_api import Api, ROOT
import json, os

env = dict(line.split('=', 1) for line in (ROOT/'deploy/.env').read_text('utf8').splitlines()
           if '=' in line and not line.lstrip().startswith('#'))
model_name = os.environ.get('WORK_AI_MODEL', env.get('WORK_AI_MODEL', ''))
if not model_name:
    raise SystemExit('Set WORK_AI_MODEL, WORK_AI_BASE_URL and WORK_AI_API_KEY in deploy/.env first.')
api = Api()
provider_name = 'DeepSeek 模型服务' if model_name.startswith('deepseek') else '企业语言模型服务'
provider = next((p for p in api('/ai1/provider/page?pageNo=1&pageSize=100')['list'] if p['name']==provider_name), None)
data = {'name':provider_name,'baseUrl':'${WORK_AI_BASE_URL}','apiKey':'${WORK_AI_API_KEY}',
        'headers':{},'status':0,'remark':'企业配置的对话接口，连接与密钥由部署环境提供'}
if provider:
    pid=provider['id']; api('/ai1/provider/update',{**data,'id':pid},method='PUT')
else: pid=api('/ai1/provider/create',data)
models=api(f'/ai1/model/page?providerId={pid}&pageNo=1&pageSize=100')['list']
model=next((m for m in models if m['model']==model_name and m['type']==0),None)
mid=model['id'] if model else api('/ai1/model/create',{'providerId':pid,'name':model_name,'model':model_name,'type':0,'status':0})
manifest=json.loads((ROOT/'.runtime/native-ai.json').read_text('utf8'))
fields=['name','introduction','systemPrompt','knowledgeBaseIds','mcpIds','skillIds','memoryEnabled']
for item in manifest['agents']:
    current=api('/ai1/agent/get?id='+str(item['id']))
    api('/ai1/agent/update',{**{k:current.get(k) for k in fields},'id':current['id'],'providerId':pid,'modelId':mid},method='PUT')
manifest['chatModelId']=mid;manifest['chatProviderId']=pid
(ROOT/'.runtime/native-ai.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),'utf8')
connection=api('/ai1/provider/test?id='+str(pid),{},'POST')
print('Configured',len(manifest['agents']),'native experts with',model_name)
print('Native provider connection check:',json.dumps(connection,ensure_ascii=False))
