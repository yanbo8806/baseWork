"""Idempotent demo resources created through native services, preserving later user edits."""
from work_api import Api,ROOT,sql,quote
import json

api=Api()
deployment=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text('utf8').splitlines() if '=' in line and not line.lstrip().startswith('#'))
configured_model=deployment.get('WORK_AI_MODEL','qwen3-work')
provider_name='本地语言模型' if configured_model=='qwen3-work' else ('DeepSeek 模型服务' if configured_model.startswith('deepseek') else '企业语言模型服务')
def ensure(path,data,page=None,match='name'):
    query='?pageNo=1&pageSize=100'
    if path=='/ai1/model':query+='&providerId='+str(data['providerId'])
    records=api((page or path+'/page')+query)
    records=records.get('list',[]) if isinstance(records,dict) else records
    old=next((v for v in records if v.get(match)==data.get(match)),None)
    if old:return old['id'],False
    new=api(path+'/create',data)
    print('Created',data.get('name',path),flush=True)
    return new,True

chat_provider,_=ensure('/ai1/provider',{'name':provider_name,'baseUrl':'${WORK_AI_BASE_URL}','apiKey':'work-local' if configured_model=='qwen3-work' and not deployment.get('WORK_AI_API_KEY') else '${WORK_AI_API_KEY}','headers':{},'status':0,'remark':'当前企业配置的语言模型，接口和密钥由部署环境提供'})
embed_provider,_=ensure('/ai1/provider',{'name':'本地知识嵌入','baseUrl':'http://embedding:8080/v1','apiKey':'work-local','headers':{},'status':0,'remark':'BGE-M3 多语言向量模型 / MIT'})
chat_model,_=ensure('/ai1/model',{'name':configured_model,'model':configured_model,'providerId':chat_provider,'type':0,'status':0})
embed_model,_=ensure('/ai1/model',{'name':'BGE-M3 文档检索','model':'bge-m3','providerId':embed_provider,'type':1,'status':0})
knowledge={}
for key,name in [('office','办公制度'),('products','通信产品与销售'),('operations','设备运维'),('park','园区与工程值班')]:
    kid,_=ensure('/ai1/knowledge',{'name':name+'（演示）','description':'自主编写的虚构企业知识，用于真实 RAG 演示。','embeddingProviderId':embed_provider,'embeddingModelId':embed_model,'chunkSize':450,'chunkOverlap':70,'topK':3,'status':0})
    knowledge[key]=kid
    documents=api('/ai1/knowledge/document/page?knowledgeBaseId='+str(kid)+'&pageNo=1&pageSize=100')['list']
    title=name+'手册.md'
    if not any(d['name']==title for d in documents):
        did=api('/ai1/knowledge/document/create',{'knowledgeBaseId':kid,'name':title,'content':(ROOT/f'deploy/demo/knowledge/{key}.md').read_text('utf8')})
    else:
        did=next(d['id'] for d in documents if d['name']==title)
    doc=api('/ai1/knowledge/document/get?id='+str(did))
    if not doc.get('chunkCount'):
        chunks=api('/ai1/knowledge/document/vectorize?id='+str(did),method='POST')
        assert chunks>0,(title,chunks)
        print('Vectorized',title,chunks,'chunks',flush=True)

experts=[
 ('经营分析专家','把真实经营统计整理成决策依据与下一步行动。','products','sales','data-analysis','经营数据分析','先调用 querySalesSummary 查询事实。分开列出数据事实、局限、行动建议。金额不能视为收入，不计算没有分母的比例。'),
 ('客户经理助手','辅助拜访准备、客户跟进、专线与物联方案。','products','sales','user','客户跟进计划','涉及已有客户和商机先调用 querySalesSummary。输出客户诉求、待确认问题、跟进动作。未查到客户信息时不要编造。'),
 ('设备运维专家','结合原生设备状态、告警和运维手册定位问题。','operations','devices','cpu','设备告警分析','先调用 queryDeviceStatus。结合运维知识解释状态、可能原因、核实步骤与复测要求。只提出建议，不自动执行控制。'),
 ('园区值班助手','整理环境、门禁、能源与工程现场的交接记录。','park','devices','office-building','园区交接班','先查询 queryDeviceStatus，区分传感器告警、视频检测与人工演练。形成简短交接班记录，不编造现场确认和通知。'),
 ('制度问答专家','根据企业制度回答差旅、报销、权限与服务流程。','office',None,'collection','制度问答','优先引用已检索到的制度标题及具体条目。资料不足时说明待确认。对报销和差旅回答预算阈值、审批人、时限与附件。'),
 ('办公写作助手','将零散信息整理成纪要、周报和工作计划。','office',None,'edit-pen','办公文稿整理','将输入整理为目标、进展、问题、行动、负责人和期限。缺失信息用待补充，不捏造人名、数字或完成状态。')
]
manifest=[]
for index,(name,intro,kkey,tool,icon,skillname,instruction) in enumerate(experts):
    sid,created=ensure('/ai1/skill',{'name':f'work-{kkey}-{index+1}','description':skillname+'：'+intro,'version':'1.0.0','status':0})
    if created:
        files=api('/ai1/skill/file/list?skillId='+str(sid))
        f=next(v for v in files if v['name']=='SKILL.md')
        body=f'---\nname: work-{kkey}-{sid}\ndescription: {intro}\n---\n\n# {skillname}\n\n{instruction}\n\n输出使用中文，建议与已确认事实分开。本文是文档技能，无需执行 Shell 或访问服务器文件。'
        api('/ai1/skill/file/update-content',{'id':f['id'],'content':body},method='PUT')
    aid,created=ensure('/ai1/agent',{'name':name,'introduction':intro,'providerId':chat_provider,'modelId':chat_model,
        'systemPrompt':f'你是企业工作台中的{name}。{instruction} 使用中文，先给出结论，保持简洁。不要声称执行了未调用的工具或操作。使用知识库上下文时注明文档名称；没有数据就明确说不知道。不要输出长篇思维推导。',
        'knowledgeBaseIds':[knowledge[kkey]],'mcpIds':[],'skillIds':[sid],'memoryEnabled':True,'status':0})
    if created:
        api('/ai1/agent/update-status',{'id':aid,'status':0},method='PUT')
    if tool:sql(f'INSERT IGNORE INTO work_agent_tool_binding (tenant_id,agent_id,tool_name) VALUES (1,{aid},{quote(tool)})')
    manifest.append({'id':aid,'name':name,'icon':'ep:'+icon,'knowledgeId':knowledge[kkey],'skillId':sid})
(ROOT/'.runtime/native-ai.json').write_text(json.dumps({'agents':manifest,'knowledge':knowledge,'chatModelId':chat_model,'chatProviderId':chat_provider,'embeddingModelId':embed_model},ensure_ascii=False,indent=2),'utf8')
print('Native AI resources ready',flush=True)
