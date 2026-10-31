"""Create one clearly fictional mobile customer for the business demo account, once."""
from pathlib import Path
import json,urllib.request
ROOT=Path(__file__).resolve().parents[1]
accounts=json.loads((ROOT/'.runtime/demo-accounts.json').read_text('utf8'))
headers={'Content-Type':'application/json','tenant-id':'1'}
def api(path,data=None):
 req=urllib.request.Request('http://localhost:8080/admin-api'+path,headers=headers,data=None if data is None else json.dumps(data,ensure_ascii=False).encode())
 result=json.load(urllib.request.urlopen(req,timeout=30));assert result['code']==0,(path,result.get('msg'));return result['data']
s=api('/system/auth/login',{'username':accounts['demo']['username'],'password':accounts['demo']['password']})
headers['Authorization']='Bearer '+s['accessToken']
info=api('/system/auth/get-permission-info');uid=info['user']['id']
name='移动办公示例客户（演示）'
customers=api('/work/mobile/customers?search='+urllib.parse.quote(name))['list']
if not customers:
 cid=api('/crm/customer/create',{'name':name,'ownerUserId':uid,'level':2,'industryId':1,'source':1,'detailAddress':'华东虚构演示园区','remark':'专供 workdemo 演示移动拜访'})
 api('/crm/business/create',{'name':'移动办公示例专线商机（演示）','customerId':cid,'ownerUserId':uid,'statusTypeId':10001,'discountPercent':0,
    'products':[{'productId':10001,'productPrice':36000,'businessPrice':36000,'count':1}]})
 print('Created fictional customer and opportunity for workdemo')
else:print('Existing mobile demo customer retained')
