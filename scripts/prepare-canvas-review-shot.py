import json,uuid
from work_api import ROOT,Api
from composition_api import client
admin,suffix=client();folder=ROOT/'.runtime/appliance';file=folder/('canvas-demo'+suffix+'.json');s=json.loads(file.read_text('utf8'));accounts=json.loads((folder/('canvas-accounts'+suffix+'.json')).read_text('utf8'))
def login(role):
 a=Api.__new__(Api);a.base=admin.base;a.headers={'Content-Type':'application/json','tenant-id':admin.headers['tenant-id']};r=a('/system/auth/login',{k:accounts[role][k] for k in ['username','password']});a.headers['Authorization']='Bearer '+r['accessToken'];return a
d=login('designer');e=login('employee');base='/work/workspace/apps/'+s['app']
if not any(r['employee_no']=='RD004' for r in d(base+'/entities/employees/rows')['items']):d(base+'/entities/employees/rows',{'employee_no':'RD004','name':'周亦（演示）','department':'研发部','grade':'P3','years':3,'score':90,'hours':32,'certificate':'有效'})
if 'reviewReceipt' not in s:
 path='/work/portal/apps/'+s['formEntry']+'/form';p=e(path);r=e(path,{'version':p['version'],'nonce':p['nonce'],'requestKey':uuid.uuid4().hex,'answers':{'employee_no':'RD004','name':'周亦（演示）','current_grade':'P3','target_grade':'P4','years':3,'score':90,'hours':32,'certificate':'有效','urgent':False,'notes':'演示：符合资格的第二名员工'}});s['reviewReceipt']=r['receipt'];file.write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8')
print('Additional real approval queued for clean final recording')
p=ROOT/'scripts/canvas-browser.cjs';text=p.read_text('utf8')
text=text.replace("await start('reviewer','/workspace/home?app='+state.app+'&view=journey&section=inbox');await page.locator('.workspace-inbox')", "await start('reviewer','/workspace/home');await nav('我的待办');await page.locator('.workspace-inbox')")
text=text.replace("d.getByText('林晓（演示）',{exact:true})", "d.getByText('周亦（演示）',{exact:true})")
text=text.replace("fs.writeFileSync(evidenceFile,JSON.stringify(evidence,null,2))", "fs.writeFileSync(evidenceFile,JSON.stringify({...evidence,shots:{...(fs.existsSync(evidenceFile)?JSON.parse(fs.readFileSync(evidenceFile)).shots:{}),...evidence.shots}},null,2))")
p.write_text(text,'utf8')
