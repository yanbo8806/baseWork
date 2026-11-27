"""Seed a native TinyFlow input/template/output workflow and a real model workflow."""
import json
import sys
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf-8')
api=Api()
def graph(model_id=None):
    start={'id':'start','type':'startNode','position':{'x':80,'y':100},'data':{'title':'输入业务需求','parameters':[{'name':'topic','dataType':'String','required':True,'refType':'input','description':'需求主题','defaultValue':'企业协同工作台'}]}}
    if model_id:
        middle={'id':'assistant','type':'llmNode','position':{'x':440,'y':100},'data':{'title':'AI 整理行动清单','llmId':str(model_id),'systemPrompt':'你是企业办公助手，仅根据输入生成三条简短行动建议，不声称已经执行。','userPrompt':'围绕以下主题输出三条下一步行动，每条不超过30字：{{topic}}','parameters':[{'name':'topic','dataType':'String','refType':'ref','ref':'start.topic'}],'outType':'text','temperature':0.4,'outputDefs':[{'name':'output','dataType':'String'}]}}
    else:
        middle={'id':'format','type':'templateNode','position':{'x':440,'y':100},'data':{'title':'整理需求说明','parameters':[{'name':'topic','dataType':'String','refType':'ref','ref':'start.topic'}],'template':'需求主题：#(topic)\n下一步：明确范围 → 配置权限 → 验证并交付。','outputDefs':[{'name':'output','dataType':'String'}]}}
    end={'id':'end','type':'endNode','position':{'x':820,'y':100},'data':{'title':'输出结果','outputDefs':[{'name':'result','dataType':'String','refType':'ref','ref':middle['id']+'.output'}]}}
    return {'nodes':[start,middle,end],'edges':[{'id':'e1','source':'start','target':middle['id']},{'id':'e2','source':middle['id'],'target':'end'}]}
def seed(client,name,code,workflow):
    existing=client('/ai/workflow/page?pageNo=1&pageSize=100')['list'];item=next((r for r in existing if r['code']==code),None)
    id=item['id'] if item else client('/ai/workflow/create',{'name':name,'code':code,'status':0,'remark':'可编辑、可测试的基座工作流演示','graph':json.dumps(workflow,ensure_ascii=False)})
    return {'id':id,'name':name,'code':code}
out=[seed(api,'需求整理工作流（无需模型）','WORK_TEMPLATE_DEMO',graph())]
models=api('/ai/model/simple-list?type=1');model=next(m for m in models if m['name']=='平台 DeepSeek 对话与写作')
out.append(seed(api,'AI 行动清单工作流','WORK_AI_DEMO',graph(model['id'])))
entry=next(t for t in json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))['tenants'] if t['code']=='ai')
client=Api.__new__(Api);client.base=api.base;client.headers={'Content-Type':'application/json','tenant-id':str(entry['id'])}
login=client('/system/auth/login',{'username':entry['username'],'password':entry['password']});client.headers['Authorization']='Bearer '+login['accessToken']
out.append(seed(client,'B企业需求整理流程','B_TEMPLATE_DEMO',graph()))
result=client('/ai/workflow/test',{'id':out[-1]['id'],'params':{'topic':'B企业智能办公'}},timeout=25)
assert 'B企业智能办公' in json.dumps(result,ensure_ascii=False),result
print('B tenant template workflow executed:',json.dumps(result,ensure_ascii=False),flush=True)
(ROOT/'.runtime/workflow-demo.json').write_text(json.dumps({'workflows':out,'templateResult':result},ensure_ascii=False,indent=2),'utf8')
if '--run-model' in sys.argv:
    result=api('/ai/workflow/test',{'id':out[1]['id'],'params':{'topic':'完善企业会议室预约'}},timeout=90)
    print('Native AI workflow result:',json.dumps(result,ensure_ascii=False),flush=True)
    (ROOT/'.runtime/workflow-ai-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
