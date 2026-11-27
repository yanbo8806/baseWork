"""Add an AI1 expert that can call the published MaxKB knowledge workflow."""
import json
from work_api import Api,ROOT,sql,quote
api=Api()
provider_name='AI 应用演示 · 本地模型'
providers=api('/ai1/provider/page?pageNo=1&pageSize=100')['list']
provider=next((p for p in providers if p['name']==provider_name),None)
provider_id=provider['id'] if provider else api('/ai1/provider/create',{'name':provider_name,'baseUrl':'http://work-maxkb-demo-model-1:8080/v1','apiKey':'work-local','headers':{},'status':0,'remark':'本机 Qwen3 4B，独立演示服务'})
models=api('/ai1/model/page?providerId='+str(provider_id)+'&pageNo=1&pageSize=100')['list']
model=next((m for m in models if m['model']=='work-maxkb-local'),None)
model_id=model['id'] if model else api('/ai1/model/create',{'name':'Qwen3 4B · 应用演示','model':'work-maxkb-local','providerId':provider_id,'type':0,'status':0})
name='企业应用助手'
agents=api('/ai1/agent/page?pageNo=1&pageSize=100')['list']
agent=next((a for a in agents if a['name']==name),None)
agent_id=agent['id'] if agent else api('/ai1/agent/create',{'name':name,'introduction':'调用已发布的 MaxKB 知识流程，回答企业制度和产品问题。','providerId':provider_id,'modelId':model_id,
    'systemPrompt':'你是企业应用助手。回答企业制度、报销、出差和产品问题时，必须先调用 askWorkKnowledge 取得实际资料和答案，再简短转述，并注明资料与运行编号。工具失败时说明未完成。不要编造制度，不要输出思考过程。',
    'knowledgeBaseIds':[],'mcpIds':[],'skillIds':[],'memoryEnabled':False,'status':0})
api('/ai1/agent/update-status',{'id':agent_id,'status':0},method='PUT')
sql('INSERT IGNORE INTO work_agent_tool_binding (tenant_id,agent_id,tool_name) VALUES (1,'+str(agent_id)+",'maxkb')")
(ROOT/'.runtime/maxkb/expert.json').write_text(json.dumps({'agentId':agent_id,'name':name,'providerId':provider_id,'modelId':model_id},ensure_ascii=False,indent=2),encoding='utf-8')
print('AI1 expert ready:',agent_id)
