from work_api import Api,ROOT
import json,time
api=Api('demo')
status=api('/work/ai/status')
assert status['model']=='deepseek-v4-flash' and status['available'],status
rid=api('/work/ai/reports',{'kind':'daily','question':'根据我的授权业务数据生成简洁销售日报，列出三条下一步行动。'})
for _ in range(90):
    report=api('/work/ai/reports/'+str(rid))
    if report['status'] in ['completed','failed']:break
    time.sleep(2)
assert report['status']=='completed',report.get('errorMessage')
assert report['model']=='deepseek-v4-flash'
assert '数据事实' in report['answer'] and '模型建议' in report['answer']
(ROOT/'.runtime/deepseek-report-verification.json').write_text(json.dumps({'id':rid,'status':report['status'],'model':report['model'],'durationMs':report['durationMs'],'answer':report['answer']},ensure_ascii=False,indent=2),'utf8')
print('PASS DeepSeek report generated with current-user data',rid,report['durationMs'],'ms')
