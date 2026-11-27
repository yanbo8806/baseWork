"""Create a normal community-edition MCP tool and editable agent using a scoped Work API."""
import os,sys,json,uuid
from pathlib import Path
sys.path.insert(0,'/opt/maxkb-app/apps');os.environ.setdefault('DJANGO_SETTINGS_MODULE','maxkb.settings')
import django
django.setup()
from users.models import User
from tools.models import Tool
from application.models import Application,ApplicationAccessToken
from application.serializers.application import ApplicationOperateSerializer
from models_provider.models import Model
input=json.load(sys.stdin);admin=User.objects.get(username='admin');model=Model.objects.get(name='Work 演示对话模型',workspace_id='default')
servers={'work-collection':{'url':'http://work-workbench-api-1:48080/admin-api/work/form-tools/mcp','transport':'streamable_http','headers':{'Authorization':'Bearer '+input['key']}}}
tool,created=Tool.objects.get_or_create(name='Work 收集统计 · 业务接口',workspace_id='default',defaults={'user':admin,'folder_id':'default','desc':'真实读取一个收集应用的汇总统计；不含个人原始文本','tool_type':'MCP','code':json.dumps(servers),'is_active':True})
if not created:tool.code=json.dumps(servers);tool.is_active=True;tool.save()
def node(id,type,name,x,data=None,fields=None):return {'id':id,'type':type,'x':x,'y':650,'properties':{'stepName':name,'height':1000,'node_data':data or {},'config':{'fields':fields or [],'globalFields':[]},'fields':fields or [],'globalFields':[]}}
name='收集统计助手（接口演示）'
nodes=[node('base-node','base-node','基本信息',350,{'name':name,'desc':'通过原生 MCP 节点调用 Work 业务 API，汇总问卷数量与选项分布。','prologue':'请查询当前问卷的提交数量和满意度分布，只引用接口返回的数据。'}),node('start-node','start-node','开始',1100,fields=[{'label':'问题','value':'question'}]),
 node('collection','mcp-node','表单统计',1650,{'mcp_servers':'{}','mcp_server':'work-collection','mcp_tool':'get_collection_summary','mcp_tool_id':str(tool.id),'mcp_source':'referencing','tool_params':{}},[{'label':'接口结果','value':'result'}]),
 node('answer','ai-chat-node','分析答复',2200,{'model_id':str(model.id),'model_id_type':'custom','system':'你是问卷统计助手。必须只引用提供的实际接口数据，不编造人数、满意度百分比或操作。回答不超过200字，说明统计口径。','prompt':'接口返回：{{表单统计.result}}\n问题：{{开始.question}}','dialogue_number':0,'is_result':True,'model_params_setting':{'temperature':0.1,'max_tokens':700},'model_setting':{'reasoning_content_enable':False},'dialogue_type':'WORKFLOW'},[{'label':'回答','value':'answer'}])]
chain=['start-node','collection','answer'];edges=[]
for i,(a,b) in enumerate(zip(chain,chain[1:])):edges.append({'id':'e'+str(i),'type':'app-edge','sourceNodeId':a,'targetNodeId':b,'sourceAnchorId':a+'_right','targetAnchorId':b+'_left','startPoint':{'x':1280+550*i,'y':650},'endPoint':{'x':1470+550*i,'y':650},'pointsList':[],'properties':{}})
app,created=Application.objects.get_or_create(name=name,workspace_id='default',defaults={'user':admin,'model':model,'type':'WORK_FLOW','folder_id':'default','desc':nodes[0]['properties']['node_data']['desc'],'prologue':nodes[0]['properties']['node_data']['prologue'],'work_flow':{'nodes':nodes,'edges':edges},'long_term_enable':False})
if created:ApplicationOperateSerializer(data={'workspace_id':'default','user_id':str(admin.id),'application_id':str(app.id)}).publish({})
token=ApplicationAccessToken.objects.get(application_id=app.id)
print(json.dumps({'toolId':str(tool.id),'applicationId':str(app.id),'designUrl':'/admin/application/workspace/'+str(app.id)+'/workflow','chatUrl':'/chat/'+token.access_token},ensure_ascii=False))
