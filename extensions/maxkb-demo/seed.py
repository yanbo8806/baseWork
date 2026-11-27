"""Seed fictional templates through native serializers; never overwrite edited apps."""
import os
import sys
import json
from pathlib import Path
sys.path.insert(0,'/opt/maxkb-app/apps')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from django.db import transaction
from users.models import User
from models_provider.models import Model
from common.utils.rsa_util import rsa_long_encrypt
from application.models import Application,ApplicationAccessToken
from application.serializers.application import ApplicationOperateSerializer
from knowledge.models import Knowledge
from knowledge.serializers.knowledge import KnowledgeSerializer

settings=json.load(sys.stdin)
admin=User.objects.get(username='admin')
marker=Path('/opt/maxkb/work-demo-initialized')
if not marker.exists():
    admin.set_password(settings['adminPassword']);admin.save()

model,_=Model.objects.get_or_create(name='Work 演示对话模型',workspace_id='default',defaults={
    'model_type':'LLM','model_name':settings['model'],'user':admin,'provider':'model_openai_provider',
    'credential':rsa_long_encrypt(json.dumps({'api_base':settings['baseUrl'],'api_key':settings.get('apiKey') or 'work-local'})),
    'model_params_form':[]})
embedding=Model.objects.filter(model_type='EMBEDDING').first()
if not embedding:
    raise RuntimeError('Native embedding model is not ready')
knowledge=Knowledge.objects.filter(name='Work 企业资料（演示）',workspace_id='default').first()
if not knowledge:
    result=KnowledgeSerializer.Create(data={'workspace_id':'default','user_id':str(admin.id)}).save_base({
        'name':'Work 企业资料（演示）','folder_id':'default','desc':'自主编写的虚构制度和产品资料，仅用于演示。',
        'embedding_model_id':str(embedding.id),'documents':[
            {'name':'Work 差旅与报销制度（演示）.md','paragraphs':[
                {'title':'出差申请与审批','content':'本文为虚构演示制度。出差前填写目的地、日期、事由和预算，经直属主管批准后出行。预算超过5000元需部门负责人复核。'},
                {'title':'报销材料与时限','content':'本文为虚构演示制度。出差结束后10个工作日内提交报销。附件包括已批准的出差申请、合规发票、行程单和费用明细。资料缺失时退回补充，不代表审批通过。'},
                {'title':'客户资料管理','content':'本文为虚构演示制度。客户资料仅向负责人及获得授权的人员开放。拜访记录应区分客户原话、已确认事实和后续建议。发送报价和修改订单需要岗位授权。'}]},
            {'name':'Work 设备服务产品手册（演示）.md','paragraphs':[
                {'title':'智能设备试用服务','content':'本文为虚构产品资料。设备试用服务支持20套以内的场景验证。正式报价需确认型号、数量、安装地点、网络条件和维保期限。试用不等于已成交。'},
                {'title':'售后故障登记','content':'本文为虚构产品资料。设备出现故障时，记录序列号、故障时间、现场现象和相关照片，先检查供电和网络，再提交售后处理。不得绕过审批远程操作生产设备。'}]}]})
    knowledge=Knowledge.objects.get(name='Work 企业资料（演示）',workspace_id='default')
from knowledge.models import Embedding
if not Embedding.objects.filter(knowledge_id=knowledge.id).exists():
    from knowledge.task.embedding import embedding_by_knowledge
    embedding_by_knowledge.run(str(knowledge.id),str(embedding.id))

def node(nid,kind,name,x,data=None,fields=None):
    return {'id':nid,'type':kind,'x':x,'y':650,'properties':{'stepName':name,'height':1000,
        'node_data':data or {},'config':{'fields':fields or [],'globalFields':[]},'fields':fields or [],'globalFields':[]}}

def graph(template,integrated):
    nodes=[node('base-node','base-node','基本信息',350,{'name':template['name'],'desc':template['description'],'prologue':template['question']}),
           node('start-node','start-node','开始',1100,fields=[{'label':'用户问题','value':'question'}])]
    chain=['start-node'];prompt=template['prompt'].replace('knowledge.data','企业知识检索.data').replace('start-node.question','开始.question').replace('work-data.result','业务数据.result')
    if template['code']=='knowledge':
        nodes.append(node('knowledge','search-knowledge-node','企业知识检索',1650,{
            'knowledge_id_list':[str(knowledge.id)],'knowledge_setting':{'top_n':3,'similarity':0.2,'search_mode':'embedding','max_paragraph_char_number':5000},
            'question_reference_address':['start-node','question'],'show_knowledge':True,'search_scope_type':'custom','search_scope_source':'knowledge','search_scope_reference':[]},
            [{'label':'检索结果','value':'data'},{'label':'引用分段','value':'paragraph_list'}]));chain.append('knowledge')
    elif integrated:
        nodes.append(node('work-data','tool-node','业务数据',1650,{
            'input_field_list':[],'code':'def main():\n    return "请从 Work AI 应用中心运行，业务身份由平台注入。"',
            'work_connector':template['connector'],'is_result':False},[{'label':'业务结果','value':'result'}]));chain.append('work-data')
    else:
        prompt='请处理用户提供的材料：{{开始.question}}'
    nodes.append(node('answer','ai-chat-node','分析与答复',2200,{'model_id':str(model.id),'model_id_type':'custom',
        'system':template['system'],'prompt':prompt,'dialogue_number':0,'is_result':True,
        'model_params_setting':{'temperature':0.2,'max_tokens':1500},'model_setting':{'reasoning_content_enable':False},'dialogue_type':'WORKFLOW'},
        [{'label':'回答','value':'answer'}]));chain.append('answer')
    edges=[]
    for index,(source,target) in enumerate(zip(chain,chain[1:])):
        edges.append({'id':f'edge-{index}','type':'app-edge','sourceNodeId':source,'targetNodeId':target,
            'sourceAnchorId':source+'_right','targetAnchorId':target+'_left','properties':{},
            'startPoint':{'x':next(n['x'] for n in nodes if n['id']==source)+180,'y':650},
            'endPoint':{'x':next(n['x'] for n in nodes if n['id']==target)-180,'y':650},'pointsList':[]})
    return {'nodes':nodes,'edges':edges}

integrated=os.environ.get('WORK_EDITION')=='integrated'
templates=json.loads(Path('/opt/work-demo/templates.json').read_text())
old=json.loads(Path('/opt/maxkb/work-demo.json').read_text()) if Path('/opt/maxkb/work-demo.json').exists() else {'apps':[]}
apps=[]
for template in templates:
    if template['code']=='sales':
        template={**template,'system':template['system']+' 客户数、商机数和订单数没有逐条转化关系，严禁用订单数除以商机数判断转化率。不要自行计算百分比、平均值、比率。只列接口或用户明确给出的数值。建议最多三条，每条不超过60字。不要宣称已经核实未提供的信息。'}
    if not integrated and template['code']=='sales':
        template={**template,'description':'分析你提供的经营材料，整理数据事实、经营变化与下一步建议。',
            'question':'演示经营材料：本月客户新增12家，商机8个，已确认订单金额36万元；上月订单金额30万元。请概括变化，并列出三项后续建议。',
            'steps':['输入经营材料','模型分析','行动建议']}
    if not integrated and template['code']=='followup':
        template={**template,'description':'将零散拜访笔记整理为结构清晰的跟进草稿，核对后可复制使用。',
            'steps':['输入拜访笔记','提取事项','生成草稿']}
    previous=next((a for a in old['apps'] if a['code']==template['code']),None)
    app=Application.objects.filter(id=previous['id']).first() if previous else None
    if app and settings.get('refreshTemplates'):
        app.work_flow=graph(template,integrated);app.prologue=template['question'];app.desc=template['description'];app.save()
        ApplicationOperateSerializer(data={'workspace_id':'default','user_id':str(admin.id),'application_id':str(app.id)}).publish({})
    if not app:
        app=Application.objects.create(name=template['name'],desc=template['description'],prologue=template['question'],
            user=admin,model=model,type='WORK_FLOW',folder_id='default',workspace_id='default',long_term_enable=False,
            work_flow=graph(template,integrated))
        ApplicationOperateSerializer(data={'workspace_id':'default','user_id':str(admin.id),'application_id':str(app.id)}).publish({})
    token=ApplicationAccessToken.objects.get(application_id=app.id)
    apps.append({**template,'id':str(app.id),'chatUrl':'/chat/'+token.access_token,
                 'designUrl':'/admin/application/workspace/'+str(app.id)+'/workflow'})
codes={a['code'] for a in apps}
apps += [a for a in old['apps'] if a['code'] not in codes]
Path('/opt/maxkb/work-demo.json').write_text(json.dumps({'apps':apps,'knowledgeId':str(knowledge.id),'modelId':str(model.id)},ensure_ascii=False))
marker.touch()
print(json.dumps({'apps':[{'code':a['code'],'id':a['id']} for a in apps],'knowledgeId':str(knowledge.id),'model':model.model_name},ensure_ascii=False))
