"""Isolated synthetic MCP service. Only authored fixtures; no filesystem/database/business writes."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json
PRODUCTS=[{'sku':'ST-100','name':'工业温湿度传感器','unitPrice':680,'stock':36,'leadDays':3,'warrantyMonths':24},{'sku':'GW-200','name':'边缘采集网关','unitPrice':1680,'stock':12,'leadDays':5,'warrantyMonths':24},{'sku':'CAM-300','name':'巡检摄像头','unitPrice':980,'stock':20,'leadDays':4,'warrantyMonths':12}]
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def send(self,code,value=None):
  self.send_response(code);self.send_header('Content-Type','application/json');self.end_headers()
  if value is not None:self.wfile.write(json.dumps(value,ensure_ascii=False).encode())
 def do_GET(self):self.send(200,{'service':'Work authored demo MCP','ready':True}) if self.path=='/health' else self.send(405)
 def do_POST(self):
  if self.path not in ('/mcp/catalog','/mcp/service'):return self.send(404)
  size=int(self.headers.get('Content-Length','0'))
  if size>20000:return self.send(413)
  try:body=json.loads(self.rfile.read(size))
  except Exception:return self.send(400)
  method=body.get('method','');rid=body.get('id',0)
  if method.startswith('notifications/'):return self.send(204)
  catalog=[{'name':'search_demo_products','description':'查询虚构商品价格、库存、交期；不是真实报价。','inputSchema':{'type':'object','properties':{'sku':{'type':'string'}},'additionalProperties':False}}]
  services=[{'name':'get_service_sla','description':'查询演示服务等级和建议；不派单、不操作设备。','inputSchema':{'type':'object','properties':{'severity':{'type':'string','enum':['normal','high','critical']}},'required':['severity'],'additionalProperties':False}},{'name':'list_training_courses','description':'查询虚构培训课程目录。','inputSchema':{'type':'object','properties':{},'additionalProperties':False}}]
  offered=catalog if self.path.endswith('catalog') else services
  if method=='initialize':result={'protocolVersion':'2025-03-26','capabilities':{'tools':{}},'serverInfo':{'name':'Work 演示 MCP','version':'1.0.0'}}
  elif method=='ping':result={}
  elif method=='tools/list':result={'tools':offered}
  elif method=='tools/call':
   p=body.get('params',{});name=p.get('name');args=p.get('arguments') or {}
   if name not in [t['name'] for t in offered]:return self.send(200,{'jsonrpc':'2.0','id':rid,'error':{'code':-32601,'message':'Unknown demo tool'}})
   if name=='search_demo_products':value={'products':[p for p in PRODUCTS if not args.get('sku') or p['sku']==str(args['sku']).upper()]}
   elif name=='get_service_sla':
    severity=args.get('severity','normal');rules={'normal':{'responseHours':24,'route':'服务台排查'},'high':{'responseHours':4,'route':'技术支持优先排查'},'critical':{'responseHours':1,'route':'通知值班负责人，人工评估停机处置'}}
    if severity not in rules:return self.send(400)
    value={'severity':severity,**rules[severity],'checks':['记录设备编号、时间和现象','核对供电与网络','生产设备操作须现场授权']}
   else:value={'courses':[{'code':'ai','name':'AI 与低代码业务应用','hours':6,'modules':['表单与数据','工具和 MCP','智能体工作流']},{'code':'quality','name':'质量闭环管理','hours':4,'modules':['质量登记','原因分析','复核改进']},{'code':'safety','name':'安全生产与巡检','hours':4,'modules':['风险识别','巡检登记','整改跟踪']}]}
   value.update({'source':'Work 自编虚构场景数据','demo':True});result={'content':[{'type':'text','text':json.dumps(value,ensure_ascii=False)}],'isError':False}
  else:return self.send(200,{'jsonrpc':'2.0','id':rid,'error':{'code':-32601,'message':'Unsupported method'}})
  self.send(200,{'jsonrpc':'2.0','id':rid,'result':result})
ThreadingHTTPServer(('0.0.0.0',8080),Handler).serve_forever()
