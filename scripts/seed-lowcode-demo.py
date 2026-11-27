"""Create editable fictional collection pages without overwriting later user edits."""
import json
from work_api import Api,ROOT
api=Api();demo=Api('demo')
common={'description':'这是可编辑的演示收集页，资料仅用于演示。','color':'#176b61','submitLabel':'提交','successMessage':'提交成功，感谢你的参与。','flow':{'mode':'collect','approvers':[]}}
required={'$required':True}
templates=[
 {**common,'name':'客户满意度调查（演示）','rules':[
  {'type':'input','field':'name','title':'称呼（选填）'},
  {'type':'radio','field':'satisfaction','title':'对本次服务是否满意？',**required,'options':[{'label':'非常满意','value':'excellent'},{'label':'满意','value':'good'},{'label':'需要改进','value':'poor'}]},
  {'type':'rate','field':'score','title':'综合评分',**required,'props':{'min':1,'max':5}},
  {'type':'input','field':'comment','title':'意见与建议','props':{'type':'textarea','rows':4}}]},
 {**common,'name':'活动报名（演示）','rules':[
  {'type':'input','field':'name','title':'姓名',**required},{'type':'input','field':'contact','title':'联系方式',**required},
  {'type':'select','field':'session','title':'场次',**required,'options':[{'label':'上午场','value':'morning'},{'label':'下午场','value':'afternoon'}]}]},
 {**common,'name':'服务申请与审核（演示）','flow':{'mode':'approval','approvers':[demo.user],'condition':{'enabled':True,'field':'budget','operator':'gte','value':'1000'}},'rules':[
  {'type':'input','field':'subject','title':'申请事项',**required},
  {'type':'inputNumber','field':'budget','title':'预计费用（元）',**required,'props':{'min':0,'max':1000000,'precision':2}},
  {'type':'input','field':'details','title':'说明',**required,'props':{'type':'textarea','rows':4}}]}
]
existing=api('/work/forms/apps');manifest=[]
for template in templates:
 app=next((a for a in existing if a['name']==template['name']),None)
 if not app:
  app=api('/work/forms/apps',template)
 if not app['publishedVersion']:
  app=api('/work/forms/apps/'+app['id']+'/publish',{'revision':app['revision']})
 manifest.append({'id':app['id'],'name':app['name'],'publicPath':app['publicPath'],'revision':app['revision']})
roles=api('/system/role/page?pageNo=1&pageSize=100')['list'];role=next(r for r in roles if r['code']=='work_demo');menus=set(api('/system/permission/list-role-menus?roleId='+str(role['id'])))
menus.update({975000,975001,975002,975003,179,180})  # Native BPM task query/update for the assigned demo reviewer.
api('/system/permission/assign-role-menu',{'roleId':role['id'],'menuIds':sorted(menus)})
(ROOT/'.runtime/lowcode-demo.json').write_text(json.dumps({'apps':manifest,'approverId':demo.user},ensure_ascii=False,indent=2),encoding='utf-8')
print('Three low-code demo pages ready; user modifications preserved.')
