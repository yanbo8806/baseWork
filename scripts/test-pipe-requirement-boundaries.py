"""Acceptance checks for exam policies, document authorization and manufacturing data coupling."""
from pathlib import Path
import importlib.util,json,uuid,urllib.parse,urllib.request
spec=importlib.util.spec_from_file_location('client',Path(__file__).with_name('pipe-customer-client.py'));c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
a=c.admin();qa=json.loads((c.ROOT/'.runtime/pipe-erp/qa-accounts.json').read_text('utf8'));scenario=json.loads((c.ROOT/'.runtime/pipe-erp/video/scenario.json').read_text('utf8'));worker=c.Api(scenario['worker']);outsider=c.Api(qa['outsider'])
evidence=json.loads((c.ROOT/'.runtime/pipe-erp/full-demo/training-verification.json').read_text('utf8'));checks=[];key=lambda:uuid.uuid4().hex
def check(name,condition=True):assert condition,name;checks.append(name);print('PASS '+name,flush=True)
course=a.pipe('courses/'+evidence['courseId']);records=[r for r in a.pipe('training-records') if r['courseId']==course['id']]
check('Trainer sees both completed five-type attempts',len(records)==2 and all(r['gradingStatus']=='GRADED' for r in records))
detail=worker.pipe('courses/'+course['id']);check('Learner never receives standard answers or rubrics',all('correct' not in q and 'rubric' not in q for q in detail['questions']))
attempt=a.pipe('training/attempts/'+records[0]['attemptId']);other=worker if attempt['userId']==qa['outsider']['userId'] else outsider
check('Cross-employee answer sheet access is rejected',other.pipe('training/attempts/'+attempt['id'],raw=True)['code']==403)
objective=a.pipe('courses/'+evidence['objectiveCourseId']);answers={q['id']:q['correct'][0] if q['type']=='FILL' else q['correct'] for q in objective['questions']}
check('Server enforces used examination limit',worker.pipe('courses/'+objective['id']+'/exam',{'answers':answers,'requestKey':key()},raw=True)['code']==409)
check('Published course cannot be edited',a.pipe('training/courses/'+course['id'],{**course,'title':'should-not-change'},raw=True)['code']==409)
hidden=a.pipe('courses',{'title':'边界验收·不当场公布 '+key()[:6],'version':'1','content':'检修前必须停机断电。','passScore':80,'maxAttempts':1,'showScores':False,'courseType':'SAFETY','questions':[{'id':'q1','type':'TRUE_FALSE','points':10,'prompt':'检修前必须停机断电。','correct':True}]})
a.pipe('courses/'+hidden+'/publish',{});a.pipe('courses/'+hidden+'/assign',{'employeeIds':[qa['outsider']['employeeId']],'dueDate':'2099-12-31'});outsider.pipe('courses/'+hidden+'/learn',{'complete':False});outsider.pipe('courses/'+hidden+'/learn',{'complete':True})
result=outsider.pipe('courses/'+hidden+'/exam',{'answers':{'q1':True},'requestKey':key()});check('Hidden score is absent from submission payload','score' not in result and 'passed' not in result and not result['scoreVisible'])
listed=next(r for r in outsider.pipe('courses') if r['id']==hidden);check('Hidden score is absent from course listing','myScore' not in listed)
rec=next(r for r in outsider.pipe('training-records') if r['courseId']==hidden);check('Hidden score is absent from training history','score' not in rec and 'passed' not in rec)
sheet=outsider.pipe('training/attempts/'+result['id']);check('Hidden score sheet has no score, grading reason or answers keys','score' not in sheet and 'gradeDetails' not in sheet and all('correct' not in q for q in sheet['questions']))
a.pipe('training/courses/'+hidden+'/release',{});visible=outsider.pipe('training/attempts/'+result['id']);check('Released objective score becomes visible',visible['score']==100 and visible['passed'])
summary=a.pipe('equipment-summary?from=2026-11-01&to=2026-11-21');machine=next(row for row in summary if row['id']==scenario['machineId']);check('Equipment aggregate includes persisted production materials repairs and energy',machine['productOutput']!='—' and machine['materialConsumption']!='—' and machine['energyKwh']>0 and machine['repairCount']>0)
check('Worker cannot read privileged equipment totals',worker.pipe('equipment-summary?from=2026-11-01&to=2026-11-21',raw=True)['code']==403)
purchases=a.pipe('purchases');check('Paid undelivered status is calculated at order level',any(row['paidPendingArrival'] and row['paidAmount']>0 and row['pendingArrivalLines']>0 for row in purchases))
runtime=json.loads((c.ROOT/'.runtime/pipe-erp/video/full-requirements/runtime.json').read_text('utf8'))
notices=a.pipe('notices');check('Production creates a warehouse or quality inbox notice',any(row['resourceType']=='report' and row['resourceId']==runtime['fullReportId'] for row in notices))
nodes=a.call('/oa/file-node/page?pageNo=1&pageSize=20&scope=my&name='+urllib.parse.quote('演示·项目现场资料-'))['list'];node=next(row for row in nodes if row['type']==1)
request=urllib.request.Request(c.BASE+'/work/pipe/office-files/'+str(node['id']),headers=a.headers);content=urllib.request.urlopen(request,timeout=60).read();check('Private database-backed office document downloads actual content',b'DN110' in content)
check('Another employee cannot download private office file',worker.pipe('office-files/'+str(node['id']),raw=True)['code']!=0)
file=c.ROOT/'.runtime/pipe-erp/full-demo/requirements-verification.json';file.write_text(json.dumps({'version':c.state['version'],'count':len(checks),'checks':checks,'hiddenCourseId':hidden},ensure_ascii=False,indent=2),'utf8')
print('Completed '+str(len(checks))+' policy and data checks.',flush=True)
