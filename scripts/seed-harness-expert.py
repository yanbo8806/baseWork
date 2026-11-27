"""Add the native chat entry and bind only the real background-task tools."""
from work_api import Api,ROOT,sql
import json
a=Api();native=json.loads((ROOT/'.runtime/native-ai.json').read_text('utf8'))
name='研发协作专家'
old=next((x for x in a('/ai1/agent/page?pageNo=1&pageSize=100')['list'] if x['name']==name),None)
if old:aid=old['id']
else:
    aid=a('/ai1/agent/create',{'name':name,'introduction':'通过 DeepSeek Harness 执行独立研发演示，查看真实代码修改、测试和验收。','providerId':native['chatProviderId'],'modelId':native['chatModelId'],
        'systemPrompt':'你是研发协作专家。先调用 queryHarnessStatus 确认运行能力。目前支持两个真实本地示例：meeting 会议出发时间算错；csv 客户导出CSV异常。用户明确要运行或修复其中案例时调用 startHarnessDemo。只咨询时解释流程，不提交。提交返回queued/running只说明已提交，不声称修改完成或测试通过。向用户提供[查看研发任务](/t/1/ai1/research)入口；如果用户所属租户不是1，链接使用其实际租户编号。任务在独立后台执行，用户可在研发协作页面查看进度、代码差异、测试结果并验收。查询结果只引用 queryHarnessTask 返回的实际数据。当前不支持修改真实企业仓库或发布GitHub PR，需要另外配置授权；不能编造PR。不要让用户提供密钥。简短中文回答。',
        'knowledgeBaseIds':[],'mcpIds':[],'skillIds':[],'memoryEnabled':False})
    a('/ai1/agent/update-status',{'id':aid,'status':0},method='PUT')
sql("INSERT IGNORE INTO work_agent_tool_binding(tenant_id,agent_id,tool_name) VALUES(1,"+str(aid)+",'harness')")
(ROOT/'.runtime/harness-expert.json').write_text(json.dumps({'id':aid,'name':name},ensure_ascii=False,indent=2),'utf8')
print('Native Harness expert entry ready:',aid)
