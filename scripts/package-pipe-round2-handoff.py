"""Publish requirement-to-chapter mapping and sanitized evidence for the new recording."""
from pathlib import Path
import json,shutil,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'deliverables/pipe-erp-round2-20261121';OUT.mkdir(exist_ok=True);story=json.loads((ROOT/'scripts/pipe-round2-story.json').read_text('utf8'));record=json.loads((ROOT/'.runtime/pipe-erp/video/round-two/recording.json').read_text('utf8'));state=json.loads((ROOT/'.runtime/pipe-erp/instance/installation.json').read_text('utf8'));timeline=json.loads((OUT/'chapters.json').read_text('utf8'))
assert state['status']=='ready';assert record['version']==state['version'];assert all(s.get('ok') and s.get('version')==state['version'] for s in record['shots'])
mapping={f'R{i:02}':[] for i in range(1,51)}
for chapter in story['chapters']:
 time=next(c['start'] for c in timeline if c['id']==chapter['id'])
 for req in chapter.get('requirements',[]):mapping[req].append({'chapter':chapter['id'],'title':chapter['title'],'seconds':round(time,2)})
assert all(mapping.values()),'Missing requirement coverage'
(OUT/'需求章节映射.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),'utf8')
for source,target in [('docs/pipe-erp-round2-review-20261121.md','需求复核与本轮补充.md'),('docs/pipe-erp-requirements-audit-20261121.md','原需求逐项核对.md'),('docs/pipe-assistant-wecom-20261121.md','企业微信与模型联调说明.md')]:shutil.copyfile(ROOT/source,OUT/target)
folder=OUT/'verification';folder.mkdir(exist_ok=True)
evidence={'followthrough-api.json':'.runtime/pipe-erp/round2/api-verification.json','followthrough-ui.json':'.runtime/pipe-erp/round2/ui-verification.json','video-business.json':'.runtime/pipe-erp/round2/video-business-evidence.json','assistant-api.json':'.runtime/pipe-erp/assistant/api-verification.json','training.json':'.runtime/pipe-erp/full-demo/training-verification.json'}
suites=[]
for name,source in evidence.items():
 data=json.loads((ROOT/source).read_text('utf8'));assert not data.get('errors');assert not any(k in json.dumps(data) for k in ['"password"','"accessToken"','"refreshToken"','"ciphertext"']);shutil.copyfile(ROOT/source,folder/name);suites.append({'file':name,'version':data['version'],'count':data['count']})
(OUT/'验收索引.json').write_text(json.dumps({'version':state['version'],'newVideoShots':len(record['shots']),'chapters':len(story['chapters']),'requirements':50,'suites':suites,'externalStatus':'Customer enterprise app, factory phone location, accounting templates and PLC remain pending on-site verification'},ensure_ascii=False,indent=2),'utf8')
video=json.loads((OUT/'视频验证.json').read_text('utf8'));seconds=int(video['durationSeconds']);text=f'''# 第二轮完整演示

打开“播放演示.html”，可按16个章节跳转。视频长约{seconds//60}分{seconds%60}秒，1920×1080，中文合成解说、内嵌字幕和独立SRT。

本片{len(record['shots'])}段全部重新录制于{record['version']}。实际系统办理、合成业务数据，未将旧片段标成新版本。需求R01—R50对应章节时间见“需求章节映射.json”。

新增质量整改、订单交期、培训完成汇总和采购对照；并将业务助手、语音拜访、模型设置及企业微信定位适配纳入同一部完整演示。完整试题导入、五类题型、两位员工考试、阅卷与成绩公布均实际办理。

企业微信仍需客户真实应用与手机联调；管家婆、金蝶通过演示Excel和回执核对，未登录客户账套。模拟设备数据明确标注。当前本地语言模型是Qwen3-4B-Instruct量化版，指定1.7B微调权重等待准确来源。

系统入口：http://localhost:8190/pipe/workbench 。手机入口：/pipe/mobile。工作台生产与质量内含质量整改、订单交期；人员与薪资内含培训完成情况；采购与库存内含采购对照。

随附验收文件标注各自测试版本，检查数不等于独立需求数。30万元预算、买断条款和正式上线范围需按现场结果与合同确认。
'''
(OUT/'使用说明.md').write_text(text,'utf8');hashes={p.relative_to(OUT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'};(OUT/'SHA256SUMS.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2),'utf8');print('New video coverage and handoff verified: '+state['version'])
