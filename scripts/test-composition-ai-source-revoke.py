import json,uuid
from work_api import ROOT,Api
a=Api();user=Api('demo');e=json.loads((ROOT/'.runtime/appliance/composition-derived-permissions.json').read_text('utf8'));original,target=e['apps'];srcbase='/work/workspace/apps/'+original;base='/work/workspace/apps/'+target;run=None
try:
 for path in [srcbase,base]:a(path+'/members/'+str(user.user),{'role':'EDITOR','rowScope':'ALL'},'PUT')
 source=a(base+'/sources')[0]['id'];check=user(base+'/checks',{'kind':'FUNDS','title':'AI来源撤权验证','leftSourceId':source,'rightSourceId':source,'config':{'leftKey':'code','rightKey':'code','fields':[{'left':'amount','right':'amount','type':'amount'}],'tolerance':0}})
 run=user(base+'/ai-runs?checkId='+check['id'],{'message':'简述核对结果，不推断资金差额原因。','requestKey':'revoke_ai_'+uuid.uuid4().hex});a(srcbase+'/members/'+str(user.user),{'role':'REMOVE','rowScope':'ALL'},'PUT');r=user('/work/ai-studio/runs/'+run['id'],raw=True);assert r['code']==403,r
 (ROOT/'.runtime/appliance/composition-ai-source-revoke.json').write_text(json.dumps({'runId':run['id'],'checks':['Check-based AI revalidates original source authorization on result and callback access']},ensure_ascii=False,indent=2),'utf8');print('PASS check-based AI refuses revoked source access')
finally:
 for path in [srcbase,base]:a(path+'/members/'+str(user.user),{'role':'REMOVE','rowScope':'ALL'},'PUT')
