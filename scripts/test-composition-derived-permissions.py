import uuid,json,time
from work_api import ROOT,Api
a=Api();user=Api('demo');tag=uuid.uuid4().hex[:6];checks=[];created=[]
def setup(name):
 app=a('/work/workspace/apps',{'name':name+' '+tag})['id'];created.append(app);base='/work/workspace/apps/'+app;m=a(base+'/model');m=a(base+'/model',{'revision':m['revision'],'definition':{'entities':[{'key':'items','name':'业务数据','fields':[{'key':'code','label':'编号','type':'text','required':True},{'key':'amount','label':'金额','type':'number','required':True}],'approval':{'enabled':False}}],'pages':[]}},'PUT');a(base+'/model/publish',{'revision':m['revision']});a(base+'/members/'+str(user.user),{'role':'EDITOR','rowScope':'ALL'},'PUT');return app,base
try:
 original,srcbase=setup('来源权限验证');target,base=setup('派生权限验证');a(srcbase+'/entities/items/rows',{'code':'SRC-1','amount':100});source=a(base+'/sources',{'name':'跨应用来源','kind':'WORKSPACE','definition':{'appId':original,'entity':'items'}})['id'];dataset=a(base+'/datasets',{'name':'授权统计','definition':{'sourceId':source,'sumField':'amount'}})['id']
 denied=a(base+'/datasets',{'name':'不支持的跨应用BI发布','definition':{'sourceId':source},'publishBi':True},raw=True);assert denied['code']!=0;checks.append('Cross-application direct BI publish rejected')
 check=user(base+'/checks',{'kind':'FUNDS','title':'授权资金核对','leftSourceId':source,'rightSourceId':source,'config':{'leftKey':'code','rightKey':'code','fields':[{'left':'amount','right':'amount','type':'amount'}],'tolerance':0}});assert check['result']['counts']['MATCH']==1
 report=user(base+'/research',{'title':'派生来源权限验证','cutoff':time.strftime('%Y-%m-%d'),'documents':[],'sourceIds':[source],'datasetIds':[dataset],'chapters':['依据'],'includeAi':False,'requestKey':'derived_'+uuid.uuid4().hex});assert user('/work/workspace/reports/'+report['id'])['id']==report['id']
 a(srcbase+'/members/'+str(user.user),{'role':'REMOVE','rowScope':'ALL'},'PUT')
 for path in [base+'/datasets/'+dataset+'/query',base+'/checks/'+check['id'],'/work/workspace/reports/'+report['id']]:assert user(path,raw=True)['code']!=0,path
 checks.append('Revoking original application blocks dependent dataset, check and report reads')
 (ROOT/'.runtime/appliance/composition-derived-permissions.json').write_text(json.dumps({'checks':checks,'apps':created},ensure_ascii=False,indent=2),'utf8');print('PASS',checks)
finally:
 for app in created:a('/work/workspace/apps/'+app+'/members/'+str(user.user),{'role':'REMOVE','rowScope':'ALL'},'PUT')
