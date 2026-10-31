from work_api import Api,ROOT
import hashlib,hmac,json,urllib.request,time
api=Api();device=next(d for d in json.loads((ROOT/'.runtime/native-devices.json').read_text('utf8')) if d['deviceName']=='work_environment_04')
key,name,secret=device['productKey'],device['deviceName'],device['deviceSecret']
cid=key+'.'+name;content='clientId'+cid+'deviceName'+name+'deviceSecret'+secret+'productKey'+key
credentials={'clientId':cid,'username':name+'&'+key,'password':hmac.new(secret.encode(),content.encode(),hashlib.sha256).hexdigest()}
def post(path,body,token=None):
    headers={'Content-Type':'application/json'}
    if token:headers['Authorization']=token
    r=urllib.request.Request('http://127.0.0.1:8092'+path,headers=headers,data=json.dumps(body).encode())
    result=json.load(urllib.request.urlopen(r,timeout=30));assert result['code']==0,result;return result['data']
token=post('/auth',credentials)['token']
request_id='work-http-delivery-'+str(time.time_ns())
post('/topic/sys/'+key+'/'+name+'/thing/property/post',{'requestId':request_id,'method':'thing.property.post','params':{'temperature':31.7}},token)
for _ in range(10):
    messages=api(f'/iot/device/message/page?deviceId={device["id"]}&method=thing.property.post&reply=false&pageNo=1&pageSize=30')['list']
    if any(m['requestId']==request_id and '31.7' in (m['params'] or '') for m in messages):break
    time.sleep(1)
else:raise AssertionError('HTTP upstream message was not persisted')
print('PASS native HTTP device authentication, upstream message and time-series logging')
