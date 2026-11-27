"""Persist editable GoView examples through the native tenant-aware report API."""
import json
import uuid
from work_api import Api, ROOT

def component(key,category,package,title,x,y,w,h,option):
    return {'id':uuid.uuid4().hex[:12],'key':key,'isGroup':False,'chartConfig':{'key':key,'chartKey':'V'+key,'conKey':'VC'+key,'title':title,'category':category,'categoryName':category,'package':package,'chartFrame':'echarts' if package=='Charts' else 'common','image':''},
        'attr':{'x':x,'y':y,'w':w,'h':h,'offsetX':0,'offsetY':0,'zIndex':-1},'styles':{'filterShow':False,'hueRotate':0,'saturate':1,'contrast':1,'brightness':1,'opacity':1,'rotateZ':0,'rotateX':0,'rotateY':0,'skewX':0,'skewY':0,'blendMode':'normal','animations':[],'animationsOpen':False,'styleEnhance':''},
        'preview':{'overFlowHidden':False},'status':{'lock':False,'hide':False},'request':{'requestDataType':0,'requestHttpType':'get','requestUrl':'','requestIntervalUnit':'second','requestContentType':0,'requestParamsBodyType':'none','requestSQLContent':{'sql':''},'requestParams':{'Body':{'form-data':{},'x-www-form-urlencoded':{},'json':'','xml':''},'Header':{},'Params':{}}},'events':{'baseEvent':{},'advancedEvents':{},'interactEvents':[]},'option':option}
def text(value,x,y,w,h,size=24,color='#dbeafe'):
    return component('TextCommon','Texts','Informations','文本',x,y,w,h,{'dataset':value,'fontSize':size,'fontColor':color,'paddingX':10,'paddingY':10,'textAlign':'left','fontWeight':'bold' if size>25 else 'normal','borderWidth':0,'borderColor':'#ffffff','borderRadius':5,'letterSpacing':1,'writingMode':'horizontal-tb','backgroundColor':'#00000000'})
def content(name):
    charts=[text(name,45,25,1100,65,34),text('虚构演示数据 · 支持拖拽编辑、调整图表、保存与预览',45,95,1100,45,18,'#94a3b8')]
    for i,(label,value) in enumerate([('年度项目','128'),('服务客户','86'),('任务完成率','92%'),('在线终端','240')]):
        charts += [text(label,50+i*292,160,260,38,18,'#94a3b8'),text(value,50+i*292,202,260,75,42,'#38bdf8')]
    bars={'legend':{'show':True,'textStyle':{'color':'#cbd5e1'}},'grid':{'left':50,'right':25,'top':55,'bottom':40},'tooltip':{'show':True,'trigger':'axis'},'xAxis':{'type':'category','axisLabel':{'color':'#cbd5e1'}},'yAxis':{'type':'value','axisLabel':{'color':'#cbd5e1'},'splitLine':{'lineStyle':{'color':'#1e3a5f'}}},'dataset':{'dimensions':['月份','计划','完成'],'source':[['6月',28,25],['7月',32,29],['8月',36,34],['9月',34,32],['10月',42,40],['11月',45,41]]},'series':[{'type':'bar','itemStyle':{'color':'#2563eb'},'barMaxWidth':25},{'type':'bar','itemStyle':{'color':'#22d3ee'},'barMaxWidth':25}]}
    charts += [text('项目交付趋势',45,302,800,42,23),component('BarCommon','Bars','Charts','柱状图',35,350,820,355,bars),text('运营重点',900,315,260,45,23),text('01  客户服务质量\n\n02  项目交付进度\n\n03  设备巡检计划\n\n04  团队协同效率',900,380,265,260,20)]
    return {'editCanvasConfig':{'projectName':name,'width':1280,'height':760,'filterShow':False,'hueRotate':0,'saturate':1,'contrast':1,'brightness':1,'opacity':1,'rotateZ':0,'rotateX':0,'rotateY':0,'skewX':0,'skewY':0,'blendMode':'normal','background':'#071329','selectColor':True,'chartThemeColor':'dark','chartThemeSetting':{},'previewScaleType':'fit'},'requestGlobalConfig':{'requestOriginUrl':'','requestInterval':30,'requestIntervalUnit':'second','requestParams':{'Body':{'form-data':{},'x-www-form-urlencoded':{},'json':'','xml':''},'Header':{},'Params':{}}},'componentList':charts}
api=Api();clients=[('平台经营数据大屏（演示）',api)]
entry=next(t for t in json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))['tenants'] if t['code']=='report')
c=Api.__new__(Api);c.base=api.base;c.headers={'Content-Type':'application/json','tenant-id':str(entry['id'])};login=c('/system/auth/login',{'username':entry['username'],'password':entry['password']});c.headers['Authorization']='Bearer '+login['accessToken'];clients.append(('C企业独立数据大屏（演示）',c))
out=[]
for name,client in clients:
    existing=client('/report/go-view/project/my-page?pageNo=1&pageSize=100')['list'];p=next((r for r in existing if r['name']==name),None)
    id=p['id'] if p else client('/report/go-view/project/create',{'name':name})
    detail=client('/report/go-view/project/get?id='+str(id))
    if not detail.get('content'):client('/report/go-view/project/update',{'id':id,'name':name,'content':json.dumps(content(name),ensure_ascii=False),'status':0,'remark':'静态虚构演示数据；可在原生设计器中修改'},method='PUT')
    out.append({'name':name,'id':id});print('Report example ready',id,flush=True)
(ROOT/'.runtime/report-demo.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),'utf8')
