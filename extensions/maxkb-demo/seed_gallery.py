"""Install editable native assets; preserve edits when a named example already exists."""
import os,sys,json,io,zipfile,uuid,hashlib
from pathlib import Path
sys.path.insert(0,'/opt/maxkb-app/apps');os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from users.models import User
from tools.models import Tool,ToolWorkflow
from tools.serializers.tool import ToolSerializer
from tools.serializers.tool_workflow import ToolWorkflowSerializer
from knowledge.models import File,FileSourceType
from application.models import Application,ApplicationAccessToken
from application.serializers.application import ApplicationOperateSerializer
from models_provider.models import Model
from common.utils.tool_code import ToolExecutor

ROOT=Path('/opt/work-demo/gallery');admin=User.objects.get(username='admin');model=Model.objects.get(name='Work 演示对话模型',workspace_id='default');assets={};tests=[]
if not model.model_params_form:
    model.model_params_form=[{'field':'temperature','label':'温度','input_type':'Slider','default_value':0.1,'attrs':{'min':0,'max':1,'step':0.1}},{'field':'max_tokens','label':'最大输出','input_type':'Slider','default_value':900,'attrs':{'min':100,'max':2000,'step':100}}];model.save()
def field(name,kind='string',source='reference'):
    return {'name':name,'type':kind,'source':source,'is_required':True,'description':name}
def tool(code,name,desc,kind='CUSTOM',inputs=None,workflow=None):
    old=Tool.objects.filter(name=name,workspace_id='default').first()
    if old:return old
    payload={'name':name,'desc':desc,'code':code or '','tool_type':kind,'folder_id':'default','input_field_list':inputs or [],'init_field_list':[]}
    if workflow:payload['work_flow']=workflow
    saved=ToolSerializer.Create(data={'workspace_id':'default','user_id':str(admin.id)}).insert(payload)
    t=Tool.objects.get(id=saved['id']);t.is_active=True;t.save();return t
def node(nid,kind,name,x,data=None,fields=None):
    fields=fields or []
    return {'id':nid,'type':kind,'x':x,'y':650,'properties':{'stepName':name,'height':900,'node_data':data or {},'config':{'fields':fields,'globalFields':[]},'fields':fields,'globalFields':[]}}
def graph(nodes,chain):
    return {'nodes':nodes,'edges':[{'id':'edge-'+str(i),'type':'app-edge','sourceNodeId':a,'targetNodeId':b,'sourceAnchorId':a+'_right','targetAnchorId':b+'_left','properties':{},'startPoint':{'x':next(n['x'] for n in nodes if n['id']==a)+180,'y':650},'endPoint':{'x':next(n['x'] for n in nodes if n['id']==b)-180,'y':650},'pointsList':[]} for i,(a,b) in enumerate(zip(chain,chain[1:]))]}
result_field=[{'label':'结果','value':'result'}]
def library(nid,label,x,t,values):return node(nid,'tool-lib-node',label,x,{'tool_lib_id':str(t.id),'input_field_list':[{**next(f for f in t.input_field_list if f['name']==k),'value':v} for k,v in values.items()],'is_result':False},result_field)
def enrich_input_metadata(flow):
    changed=False
    for n in flow.get('nodes',[]):
        if n.get('type')!='tool-lib-node':continue
        d=n.get('properties',{}).get('node_data',{});t=Tool.objects.filter(id=d.get('tool_lib_id')).first()
        if not t:continue
        for f in d.get('input_field_list',[]):
            definition=next((v for v in t.input_field_list if v['name']==f.get('name')),None)
            if definition and 'source' not in f:f.update({k:v for k,v in definition.items() if k not in f});changed=True
    return changed
def mcp_node(nid,label,x,t,server,name,params):return node(nid,'mcp-node',label,x,{'mcp_servers':'{}','mcp_tool_id':str(t.id),'mcp_source':'referencing','mcp_server':server,'mcp_tool':name,'tool_params':params},result_field)
def ai(nid,label,x,prompt,system='',skills=None):return node(nid,'ai-chat-node',label,x,{'model_id':str(model.id),'model_id_type':'custom','system':system or '你是企业业务助手。只依据已提供的数据回答。虚构场景数据必须标注为演示。不要宣称已下单、已派单或已审批。回答不超过350字。','prompt':prompt,'dialogue_number':0,'is_result':True,'model_params_setting':{'temperature':0.1,'max_tokens':900},'model_setting':{'reasoning_content_enable':False},'dialogue_type':'WORKFLOW','skill_tool_ids':skills or []},[{'label':'回答','value':'answer'}])
def app(code,name,desc,question,build,steps):
    a=Application.objects.filter(name=name,workspace_id='default').first()
    if not a:
        base=node('base-node','base-node','基本信息',350,{'name':name,'desc':desc,'prologue':question});start=node('start-node','start-node','开始',1100,fields=[{'label':'用户问题','value':'question'}]);extra=build()
        a=Application.objects.create(name=name,desc=desc,prologue=question,user=admin,model=model,type='WORK_FLOW',workspace_id='default',folder_id='default',long_term_enable=False,work_flow=graph([base,start]+extra,['start-node']+[n['id'] for n in extra]))
        ApplicationOperateSerializer(data={'workspace_id':'default','user_id':str(admin.id),'application_id':str(a.id)}).publish({})
    # A compact instruction for these two authored skill demos avoids needless planning loops.
    changed=enrich_input_metadata(a.work_flow)
    for n in a.work_flow.get('nodes',[]):
        d=n.get('properties',{}).get('node_data',{})
        base_system='你是企业业务助手。只依据已提供的数据回答。虚构场景数据必须标注为演示。不要宣称已下单、已派单或已审批。回答不超过350字。'
        if d.get('skill_tool_ids'):
            skill='training-brief' if code=='training-planner' else 'quality-review'
            old=base_system+' 这是一个单次报告任务。只需使用 read_file 读取 /skills/'+skill+'/SKILL.md 一次，然后直接输出最终报告。无需规划待办或委派子任务，不使用 task、write_todos 或 execute。'
            if d.get('system') in (base_system,old):
                d['system']=base_system+' 直接遵循绑定的技能规范输出报告，无需规划待办、执行脚本或委派子任务。';changed=True
    if changed:
        a.save();ApplicationOperateSerializer(data={'workspace_id':'default','user_id':str(admin.id),'application_id':str(a.id)}).publish({})
    token=ApplicationAccessToken.objects.get(application_id=a.id)
    return {'code':code,'id':str(a.id),'name':name,'description':desc,'question':question,'steps':steps,'connector':None,'chatUrl':'/chat/'+token.access_token,'designUrl':'/admin/application/workspace/'+str(a.id)+'/workflow'}

definitions=[('parse','采购需求结构化','按规则提取商品编号、数量与预算，明确缺省值','parse_purchase.py',[field('text')]),('quote','采购预算核算','确定性核算总价、预算差额、库存与审批阈值','quote.py',[field('request','dict'),field('catalog','array')]),('triage','售后故障分级','按故障关键词初筛等级并列出缺失信息','triage.py',[field('text')]),('merge','售后处理资料汇总','合并分级与 SLA 结果，形成可复用结构化处理建议','merge_service.py',[field('triage','dict'),field('sla','array')]),('quality','业务方案完整性检查','检查事实、原因、措施、责任、验证五项内容','quality_check.py',[field('text')])]
for key,name,desc,file,inputs in definitions:assets[key]=tool((ROOT/file).read_text(),name,desc,inputs=inputs)
for key,title,group in [('catalog','演示产品目录 MCP','catalog'),('service','演示服务与培训 MCP','service')]:
    config={key:{'url':'http://examples:8080/mcp/'+group,'transport':'streamable_http'}}
    existing=Tool.objects.filter(name=title,workspace_id='default').first()
    if existing and json.loads(existing.code).get(key,{}).get('url')=='http://127.0.0.1:8080/work-demo/example-mcp/'+group:existing.code=json.dumps(config);existing.save()
    assets[key]=tool(json.dumps(config),title,'自编虚构数据；展示跨服务工具调用，不读取平台客户或写入业务','MCP')
for key,name in [('training-brief','培训方案编制 Skill'),('quality-review','业务复核 Skill')]:
    t=Tool.objects.filter(name=name,workspace_id='default').first()
    if not t:
        buffer=io.BytesIO()
        with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as archive:archive.writestr(key+'/SKILL.md',(ROOT/'skills'/key/'SKILL.md').read_bytes())
        t=Tool.objects.create(name=name,desc='可复用的作业规范，AI 节点可绑定学习；内容为自主编写',code='',tool_type='SKILL',user=admin,folder_id='default',workspace_id='default',is_active=True)
        f=File(file_name=key+'.zip',source_type=FileSourceType.TOOL,source_id=str(t.id),meta={'skill_file':True});f.save(buffer.getvalue());t.code=str(f.id);t.save()
    if key=='training-brief' and t.label=='WORK_DEMO_TEXT_SKILL':
        old=File.objects.filter(id=t.code,source_id=str(t.id)).first()
        if old:
            with zipfile.ZipFile(io.BytesIO(old.get_bytes())) as archive:old_content=archive.read(key+'/SKILL.md')
            if hashlib.sha256(old_content).hexdigest()=='7494eeb51fba692c623731093007743921ac1b5fb0b9976fa2da3dbc622dde6e':
                buffer=io.BytesIO()
                with zipfile.ZipFile(buffer,'w',zipfile.ZIP_DEFLATED) as archive:archive.writestr(key+'/SKILL.md',(ROOT/'skills'/key/'SKILL.md').read_bytes())
                f=File(file_name=key+'.zip',source_type=FileSourceType.TOOL,source_id=str(t.id),meta={'skill_file':True});f.save(buffer.getvalue());t.code=str(f.id);t.save()
    if not t.label:t.label='WORK_DEMO_TEXT_SKILL';t.save()
    assets[key]=t

documents={'采购与交付规范.md':'# 虚构采购规范\n本材料为演示。申请总额达到5000元需审批。报价应明确型号、数量、单价、运费和交期。库存不足需人工确认。供应商承诺与实际订单状态必须分开。',
 '故障服务与验收规范.md':'# 虚构服务规范\n一般问题24小时响应，影响使用4小时响应，业务中断1小时响应。响应不等于解决。记录设备编号、故障时间和已检查项目，修复后由客户确认；不远程操作生产设备。',
 '培训组织与验收手册.md':'# 虚构培训手册\n培训前收集岗位、基础和业务问题。培训中完成一个表单网页和一个带工具的智能体。培训后以实际提交、审批记录和工具执行记录验收。'}
for key,title,selected in [('operations-source','演示运营制度资料源',list(documents)[:2]),('training-source','演示培训手册资料源',list(documents)[2:])]:
    dataset={k:documents[k] for k in selected}
    source='DOCUMENTS = '+repr(dataset)+'''
def main():
    return {"source":"自编虚构资料源","documents":[{"name":k,"content":v} for k,v in DOCUMENTS.items()]}
def get_form_list(node=None, **kwargs):
    return [{"field":"file_list","text_field":"name","value_field":"token","input_type":"Tree","attrs":{"lazy":True,"fetch_list_function":"get_file_list"},"label":"选择演示资料"}]
def get_file_list(**kwargs):
    return [{"name":k,"token":k,"leaf":True} for k in DOCUMENTS]
def get_download_file_list(**kwargs):
    chosen=kwargs.get("file_list") or list(DOCUMENTS)
    return [{"name":k,"token":k} for k in DOCUMENTS if k in [v.get("token") if isinstance(v,dict) else v for v in chosen]]
def get_down_file_list(**kwargs):
    return get_download_file_list(**kwargs)
def download(**kwargs):
    import base64
    item=kwargs.get("download_item",{});name=item.get("token") or item.get("name")
    if name not in DOCUMENTS:raise ValueError("Unknown document")
    return {"file_bytes":[base64.b64encode(DOCUMENTS[name].encode()).decode()],"name":name}
'''
    original=source
    main='def main():\n    return {"source":"自编虚构资料源","documents":[{"name":k,"content":v} for k,v in DOCUMENTS.items()]}\n'
    intermediate=source+'\n'+main
    source=source.replace(main,'')+'\n'+main
    existing=Tool.objects.filter(name=title,workspace_id='default').first()
    if existing and existing.code in (original,intermediate):existing.code=source;existing.save()
    assets[key]=tool(source,title,'知识库可选择并下载的原生数据源；内容为虚构运营制度','DATA_SOURCE')

# Two reusable native tool workflows.
for key,title,build in [
 ('purchase-flow','采购校验与预算子流程',lambda:[library('parse','提取需求',1650,assets['parse'],{'text':['global','text']}),mcp_node('catalog','查询目录',2200,assets['catalog'],'catalog','search_demo_products',{'sku':['parse','result','sku']}),library('quote','预算校验',2750,assets['quote'],{'request':['parse','result'],'catalog':['catalog','result']})]),
 ('service-flow','故障分级与响应子流程',lambda:[library('triage','故障分级',1650,assets['triage'],{'text':['global','text']}),mcp_node('sla','服务等级',2200,assets['service'],'service','get_service_sla',{'severity':['triage','result','severity']}),library('merge','整理处理资料',2750,assets['merge'],{'triage':['triage','result'],'sla':['sla','result']})])]:
    base=node('tool-base-node','tool-base-node','基本信息',350,{'name':title,'desc':'可被多个智能体复用；真实执行原生工具和 MCP 节点'})
    base['properties'].update(user_input_field_list=[{'field':'text','label':'需求文本','type':'string','required':True,'default_value':''}],user_output_field_list=[{'field':'result','label':'处理结果','type':'object','default_value':{}}])
    start=node('tool-start-node','tool-start-node','开始',1100);start['properties']['config']['globalFields']=[{'label':'需求文本','value':'text'}]
    nodes=build();last=nodes[-1]['id'];out=node('output','variable-assign-node','输出结果',3300,{'variable_list':[{'name':'处理结果','fields':['output','result'],'source':'referencing','type':'object','reference':[last,'result'],'value':''}]})
    exists=Tool.objects.filter(name=title,workspace_id='default').exists();assets[key]=tool('pass',title,'开始 → 业务工具 → MCP → 计算与输出；可视化编辑及复用','WORKFLOW',workflow=graph([base,start]+nodes+[out],['tool-start-node']+[n['id'] for n in nodes]+['output']))
    if not exists:ToolWorkflowSerializer.Operate(data={'workspace_id':'default','user_id':str(admin.id),'tool_id':str(assets[key].id)}).publish()
    else:
        workflow=ToolWorkflow.objects.get(tool=assets[key])
        if enrich_input_metadata(workflow.work_flow):
            workflow.save();ToolWorkflowSerializer.Operate(data={'workspace_id':'default','user_id':str(admin.id),'tool_id':str(assets[key].id)}).publish()

def child(nid,label,x,key):return node(nid,'tool-workflow-lib-node',label,x,{'tool_lib_id':str(assets[key].id),'input_field_list':[{'field':'text','label':'需求文本','type':'string','source':'reference','value':['start-node','question']}],'is_result':False},result_field)
apps=[]
apps.append(app('purchase-advisor','采购方案与预算顾问','需求提取、目录查询、预算核算，再形成采购建议和核对清单。','采购 ST-100 数量12，预算9000元。请核算总价、库存和审批要求，给出采购建议。',lambda:[child('budget','采购校验',1650,'purchase-flow'),ai('plan','采购建议',2200,'用户需求：{{开始.question}}\n确定性核算结果：{{采购校验.result}}\n输出预算结论、交付建议、需要人工确认的事项。'),library('check','完整性检查',2750,assets['quality'],{'text':['plan','answer']}),ai('review','复核清单',3300,'建议：{{采购建议.answer}}\n检查：{{完整性检查.result}}\n给出简短复核清单，不重复整份建议。')],['解析需求','目录 MCP','核算子流程','建议与复核']))
apps.append(app('service-advisor','售后工单诊断与响应助手','故障分级、SLA 查询、资料补全和处理计划，展示可复用子流程。','GW-200 网关今天10点频繁离线，已检查供电和网络，造成生产数据中断。请给出服务响应计划。',lambda:[child('service','服务初筛',1650,'service-flow'),library('docs','服务制度',2200,assets['operations-source'],{}),ai('answer','诊断与响应计划',2750,'用户问题：{{开始.question}}\n初筛：{{服务初筛.result}}\n制度：{{服务制度.result}}\n按故障等级、响应时限、缺失信息、排查计划回答，标注演示制度。')],['故障分级','服务 MCP','制度资料','响应计划']))
apps.append(app('training-planner','培训方案与实操教练','课程目录、培训资料源、Skill 作业规范组合生成可验收的培训方案。','为12名运营同事设计半天 AI 和低代码实操培训，他们希望做报名网页和带工具的智能体。',lambda:[mcp_node('courses','课程目录',1650,assets['service'],'service','list_training_courses',{}),library('handbook','培训资料',2200,assets['training-source'],{}),ai('answer','实操培训方案',2750,'需求：{{开始.question}}\n课程：{{课程目录.result}}\n资料：{{培训资料.result}}\n使用 training-brief 技能编制目标、安排、作业、验收。',skills=[str(assets['training-brief'].id)])],['课程 MCP','资料源','培训 Skill','实操作业']))
apps.append(app('quality-reviewer','质量整改与方案复核助手','先执行结构检查，再结合运营资料和复核 Skill 生成问题清单。','发现3台设备读数异常，原因待核实，措施是检查供电并更换探头，负责人张工，明天复核。请审阅整改方案。',lambda:[library('check','结构检查',1650,assets['quality'],{'text':['start-node','question']}),library('docs','运营依据',2200,assets['operations-source'],{}),ai('answer','整改复核',2750,'材料：{{开始.question}}\n检查：{{结构检查.result}}\n依据：{{运营依据.result}}\n使用 quality-review 技能审阅。',skills=[str(assets['quality-review'].id)])],['结构检查','制度资料','复核 Skill','验证清单']))
for key,t in assets.items():
    if t.tool_type in ('CUSTOM','DATA_SOURCE'):
        params={'parse':{'text':'采购 ST-100 数量12，预算9000'},'quote':{'request':{'quantity':12,'budget':9000},'catalog':[json.dumps({'products':[{'name':'示例传感器','sku':'ST-100','unitPrice':680,'stock':36,'leadDays':3}]})]},'triage':{'text':'设备停机，已查供电'},'merge':{'triage':{'severity':'normal'},'sla':[json.dumps({'responseHours':24})]},'quality':{'text':'发现问题，原因待核实，措施检查，负责人复核验证'}}.get(key,{})
        value=ToolExecutor().exec_code(t.code,params);tests.append({'key':key,'result':value})
        if t.tool_type=='DATA_SOURCE':
            files=ToolExecutor().exec_code(t.code,{},function_name='get_file_list')
            selected=ToolExecutor().exec_code(t.code,{'file_list':[files[0]['token']]},function_name='get_download_file_list')
            downloaded=ToolExecutor().exec_code(t.code,{'download_item':selected[0]},function_name='download')
            assert downloaded['file_bytes'] and downloaded['name']==files[0]['name']
            tests.append({'key':key+'-download','files':len(files),'downloaded':downloaded['name']})
state=Path('/opt/maxkb/work-demo.json');current=json.loads(state.read_text())
known={a['code'] for a in current['apps']};current['apps'] += [a for a in apps if a['code'] not in known];state.write_text(json.dumps(current,ensure_ascii=False))
output={'apps':apps,'tools':[{'key':key,'id':str(t.id),'name':t.name,'type':t.tool_type} for key,t in assets.items()],'toolTests':tests}
Path('/opt/maxkb/work-gallery.json').write_text(json.dumps(output,ensure_ascii=False,default=str));print(json.dumps(output,ensure_ascii=False,default=str))
