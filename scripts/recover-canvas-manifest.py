import json
from work_api import ROOT
from composition_api import client
a,suffix=client();f=ROOT/('.runtime/appliance/canvas-demo'+suffix+'.json');s=json.loads(f.read_text('utf8'));base='/work/workspace/apps/'+s['app']
for source in a(base+'/sources'):
 key={'人员档案':'employeeSource','资金台账':'fundSource','资格与培训收集':'formSource','培训证明数据库':'databaseSource'}.get(source['name'])
 if key:s[key]=source['id']
 if source['name']=='资格与培训收集':s['form']=source['definition']['formId']
if s.get('form'):s['formEntry']=a('/work/portal/apps',{'kind':'FORM','resourceId':s['form']})['id']
for d in a(base+'/datasets'):
 key={'人员职级统计':'gradeDataset','经费构成统计':'fundDataset'}.get(d['name'])
 if key:s[key]=d['id']
flows=a(base+'/flows')
if flows:s['flow']=next(v['id'] for v in flows if v['name']=='资格收集到评审报告')
s['knowledgeId']=next(k['id'] for k in a(base+'/knowledge') if '核对与报告' in k['name'])
docs=a(base+'/documents')
if docs:s['document']=docs[0]['id']
f.write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8');print('Recovered business references from authoritative records')
p=ROOT/'scripts/canvas-browser.cjs';text=p.read_text('utf8').replace("fs.writeFileSync(file,JSON.stringify(state,null,2))", "fs.writeFileSync(file,JSON.stringify({...JSON.parse(fs.readFileSync(file)),...state},null,2))")
p.write_text(text,'utf8')
