"""Create small native module examples, idempotently, retaining later user edits."""
import json
import sys
from work_api import Api, ROOT
sys.stdout.reconfigure(encoding='utf-8')
api=Api();results=[]
def ensure(client,path,data,list_path=None,key='name'):
    current=client(list_path or path+'/page?pageNo=1&pageSize=100')
    rows=current.get('list',[]) if isinstance(current,dict) else current or []
    old=next((r for r in rows if r.get(key)==data.get(key)),None)
    if old:return old['id']
    id=client(path+'/create',data)
    print('Created',path,data.get(key),id,flush=True)
    return id
def task(name,action):
    try:
        result=action();results.append({'name':name,'ok':True,'id':result});return result
    except Exception as error:
        results.append({'name':name,'ok':False,'error':str(error)[:500]});print('FAILED',name,str(error)[:250],flush=True)

room=task('OA meeting room',lambda:ensure(api,'/oa/meeting-room',{'name':'创新会议室（演示）','location':'虚构园区 A 座二层','type':1,'managerUserId':api.user,'status':0,'seatCount':12,'equipments':[1,2],'allowBooking':True,'needApproval':False,'bookingScope':0,'bookingUserIds':[],'sort':1,'fileUrls':[],'remark':'虚构演示会议室'}))
project=task('PMS project',lambda:ensure(api,'/pms/pm/project',{'name':'企业数字化基座演示项目','type':1,'level':3,'description':'演示项目与工作项管理，不对应实际生产项目','openStatus':True,'icon':'ep:office-building','startTime':'2026-11-01 00:00:00','endTime':'2026-12-31 23:59:59','memberUserIds':[api.user]}))
employee=task('HRM employee',lambda:ensure(api,'/hrm/employee',{'name':'演示员工一','jobNumber':'DEMO-001','mobile':'13800000000','entryStatus':1,'status':1,'type':1,'probation':0,'entryTime':'2026-11-01 00:00:00','postName':'项目协调员','deptId':100,'remark':'虚构演示档案，非真实员工联系方式'}))
account=task('FMS account set',lambda:ensure(api,'/fms/config/account-set',{'companyCode':'WORK-DEMO','companyName':'基座演示账套','companyProfile':'独立虚构财务演示','remark':'不对应真实财务账目'},'/fms/config/account-set/list','companyCode'))
warehouse=task('WMS warehouse',lambda:ensure(api,'/wms/warehouse',{'code':'DEMO-WH01','name':'演示中心仓','sort':1,'remark':'虚构仓储作业演示'}))

def mesItem():
    unit=ensure(api,'/mes/md/unit-measure',{'code':'DEMO-PCS','name':'件（演示）','primaryFlag':True,'primaryId':0,'changeRate':1,'status':0,'remark':'演示计量单位'})
    kind=ensure(api,'/mes/md/item-type',{'parentId':0,'code':'DEMO-PRODUCT','name':'演示成品','itemOrProduct':'PRODUCT','sort':1,'status':0,'remark':'虚构产品分类'},'/mes/md/item-type/list')
    return ensure(api,'/mes/md/item',{'code':'DEMO-SENSOR','name':'环境监测终端（演示）','specification':'演示型号','unitMeasureId':unit,'itemTypeId':kind,'safeStockFlag':True,'minStock':10,'maxStock':100,'highValue':False,'batchFlag':True,'remark':'虚构制造产品，不连接生产线'})
task('MES product',mesItem)

def mall(client,label):
    picture='/branding/assets/work-logo.svg'
    parent=ensure(client,'/product/category',{'parentId':0,'name':'演示商品','picUrl':picture,'sort':1,'status':0},'/product/category/list')
    category=ensure(client,'/product/category',{'parentId':parent,'name':'企业办公用品','picUrl':picture,'sort':1,'status':0},'/product/category/list')
    brand=ensure(client,'/product/brand',{'name':label+'演示品牌','picUrl':picture,'status':0,'sort':1,'description':'虚构品牌'})
    return ensure(client,'/product/spu',{'name':label+'办公礼盒（演示）','keyword':'演示办公礼盒','introduction':'用于展示商品规格、价格与库存','description':'<p>虚构商品，展示商城配置能力。未开通真实支付，不接受实际交易。</p>','categoryId':category,'brandId':brand,'picUrl':picture,'sliderPicUrls':[picture],'sort':1,'specType':False,'deliveryTypes':[2],'giveIntegral':0,'subCommissionType':False,'virtualSalesCount':0,'skus':[{'name':'标准款','price':9900,'marketPrice':12900,'costPrice':6500,'picUrl':picture,'stock':50,'weight':1,'volume':1,'firstBrokeragePrice':0,'secondBrokeragePrice':0,'properties':[]}]})
task('platform mall item',lambda:mall(api,'平台'))

manifest=json.loads((ROOT/'.runtime/module-tenants.json').read_text('utf8'))
def clientFor(entry):
    client=Api.__new__(Api);client.base=api.base;client.headers={'Content-Type':'application/json','tenant-id':str(entry['id'])}
    login=client('/system/auth/login',{'username':entry['username'],'password':entry['password']})
    client.headers['Authorization']='Bearer '+login['accessToken'];client.user=login['userId'];return client
for entry in manifest['tenants']:
    client=clientFor(entry)
    if entry['code']=='mall':task('A tenant mall item',lambda:mall(client,'A企业'))
    if entry['code']=='ai':
        # Keep enterprise credentials independent: no copying of the platform's real key.
        provider=task('B tenant provider configuration',lambda:ensure(client,'/ai1/provider',{'name':'B企业模型服务（待配置）','baseUrl':'https://api.deepseek.com','apiKey':'','headers':{},'status':1,'remark':'请配置本企业自己的模型 Key 后启用'}))

def nativeChatModel():
    key=ensure(api,'/ai/api-key',{'name':'平台已有模型服务','apiKey':'${WORK_AI_API_KEY}','platform':'OpenAI','url':'${WORK_AI_BASE_URL}','status':0})
    env=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text('utf8').splitlines() if '=' in line and not line.lstrip().startswith('#'))
    return ensure(api,'/ai/model',{'keyId':key,'name':'平台 DeepSeek 对话与写作','model':env.get('WORK_AI_MODEL','deepseek-v4-flash'),'platform':'OpenAI','type':1,'sort':1,'status':0,'temperature':0.4,'maxTokens':2048,'maxContexts':6})
task('native AI chat model',nativeChatModel)
(ROOT/'.runtime/expanded-demo.json').write_text(json.dumps({'results':results},ensure_ascii=False,indent=2),'utf8')
print('Seeded',sum(x['ok'] for x in results),'/',len(results),'module examples')
if any(not x['ok'] for x in results):raise SystemExit(1)
