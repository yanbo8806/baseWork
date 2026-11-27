"""Create a clearly named local fallback expert without changing existing provider or expert bindings."""
import json
import sys
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf8')
api = Api()
name = '本地备用 · 制度问答'
rows = api('/ai1/agent/page?pageNo=1&pageSize=100')['list']
existing = next((item for item in rows if item['name'] == name), None)
source = next(item for item in rows if item['name'] == '制度问答专家')
provider = next(item for item in api('/ai1/provider/page?pageNo=1&pageSize=100')['list'] if item['name'] == '本地语言模型' and item['baseUrl'] == 'http://model:8080/v1')
model = next(item for item in api('/ai1/model/page?providerId='+str(provider['id'])+'&pageNo=1&pageSize=100')['list'] if item['model'] == 'qwen3-work')
if existing:
    aid = existing['id']
else:
    current = api('/ai1/agent/get?id='+str(source['id']))
    aid = api('/ai1/agent/create', {
        'name': name, 'introduction': '本机 Qwen3 备用演示，结合演示办公制度回答问题。独立于 DeepSeek 服务，CPU 生成较慢。',
        'providerId': provider['id'], 'modelId': model['id'],
        'systemPrompt': '你是本机 Qwen3 制度问答备用助手。根据检索到的办公制度，简短回答用户问题并指出资料出处。缺少依据明确说明，不编造条款。回复不超过 150 字。',
        'knowledgeBaseIds': current.get('knowledgeBaseIds', []), 'mcpIds': [], 'skillIds': [], 'memoryEnabled': False
    })
    api('/ai1/agent/update-status', {'id':aid,'status':0},method='PUT')
record = {'agentId':aid,'name':name,'model':'qwen3-work','url':'http://localhost:8080/t/1/ai1/session?agentId='+str(aid),'primaryBindingsChanged':False}
(ROOT/'.runtime/local-demo-fallback.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
print(json.dumps(record,ensure_ascii=False))
