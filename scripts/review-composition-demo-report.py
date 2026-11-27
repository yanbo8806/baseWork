"""Save an explicitly labelled editorial draft grounded in persisted approval and update records."""
import json,urllib.request,re
from work_api import ROOT
from composition_api import client
api,edition=client();e=json.loads((ROOT/('.runtime/appliance/composition-run'+edition+'.json')).read_text('utf8'));run=api('/work/workspace/apps/'+e['appId']+'/flow-runs/'+e['runId']);assert run['state']=='COMPLETED';report=api('/work/workspace/reports/'+run['result']['report']['id']);assert report['status']=='COMPLETED'
sources=report['snapshot']['sources'];citation=lambda kind:next(s['citation'] for s in sources if s.get('type')==kind);flow=citation('FLOW');dataset=citation('DATASET');check=citation('BUSINESS_CHECK');doc=next(s['citation'] for s in sources if not s.get('type'));assert run['result']['approval']['approved'];assert run['result']['update']['grade']=='P4'
text=f'''申请与资格依据
本报告仅用于虚构演示。EMP001 张晨（演示）的申请快照为 P3 晋升 P4；任职3年、年度绩效92分、培训32学时、岗位证书有效。证明材料由演示收集页提交，不构成真实人事凭证。[{doc}]
所配置的晋升条件为任职不少于2年、绩效不低于85分、培训不少于24学时、证书有效。确定性核对结果为1条匹配、0条差异、0条缺失。该结果表示符合本次配置的规则，不能证明材料真实性。[{check}]

人工评审与档案更新
本次演示已完成原生人工审批，流程保存的 approval.approved 为 true。审批前确认了人员匹配和 P3→P4 的变更计划；随后系统完成档案写回，实际更新结果的 grade 为 P4。上述结论依据已保存的审批与写回记录，不能把档案的其他流程字段误解为本次审批未通过。[{flow}]
统计快照共4名演示人员：P3为3人，P4为1人。统计用于展示授权数据在流程执行后的联动结果，不用于评价任何真实人员。[{dataset}]

后续建议与资料局限
该申请、人员与证明均为虚构。真实业务须按企业制度核验绩效记录、培训原件和证书，并由有权限的人员确认。报告保留原始材料、知识检索、规则核对、审批及统计快照，便于回查。[{doc}] [{check}] [{flow}]
本文已按系统实际审批与回写记录校对演示事实，仍保留待人工复核状态。AI内容仅作草稿辅助，不能代替真实业务中的审核决定。'''
if report['review']['state']=='DRAFT' and report['review'].get('edited_text')!=text:
 api('/work/workspace/reports/'+report['id']+'/review',{'action':'SAVE','revision':report['review']['revision'],'text':text,'note':'演示草稿事实校对：按原生审批记录明确已通过，按实际写回结果明确P4；保留待人工复核。'},'PUT')
report=api('/work/workspace/reports/'+report['id']);allowed={s['citation'] for s in sources};assert set(re.findall(r'\[(S\d+)\]',report['result']['interpretation']))<=allowed
folder=ROOT/('.runtime/appliance/composition-report-review'+edition);folder.mkdir(exist_ok=True)
for kind in ['pdf','docx']:
 data=urllib.request.urlopen(urllib.request.Request(api.base+'/work/workspace/reports/'+report['id']+'/export?format='+kind,headers=api.headers),timeout=60).read();assert len(data)>4000;(folder/('promotion-report.'+kind)).write_bytes(data)
(folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');print('Saved sourced demo correction as draft and exported PDF/Word',edition or 'platform')
