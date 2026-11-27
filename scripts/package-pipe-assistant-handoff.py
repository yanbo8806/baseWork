"""Copy only sanitized evidence and documentation; no runtime accounts, secrets or customer DB."""
from pathlib import Path
import json,shutil,hashlib
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'deliverables/pipe-erp-assistant-20261121';FULL=ROOT/'deliverables/pipe-erp-full-requirements-20261121';state=json.loads((ROOT/'.runtime/pipe-erp/instance/installation.json').read_text('utf8'))
assert state['status']=='ready' and state['company']=='管材ERP验收企业' and state['port']==8190
sources={
 'assistant-api.json':'.runtime/pipe-erp/assistant/api-verification.json',
 'assistant-ui.json':'.runtime/pipe-erp/assistant/ui-verification.json',
 'wecom-speech.json':'.runtime/pipe-erp/assistant/wecom-speech-verification.json',
 'training.json':'.runtime/pipe-erp/full-demo/training-verification.json',
 'business.json':'.runtime/pipe-erp/customer/runtime-business-verification.json',
 'http-browser.json':'.runtime/pipe-erp/customer/runtime-ui-verification.json',
 'knowledge-and-advanced.json':'.runtime/pipe-erp/advanced-verification.json',
}
folder=OUT/'verification';folder.mkdir(exist_ok=True);suites=[]
for name,relative in sources.items():
 source=ROOT/relative;data=json.loads(source.read_text('utf8'));assert 'version' in data and 'checks' in data and not data.get('errors')
 raw=json.dumps(data,ensure_ascii=False);assert not any(term in raw for term in ['"password"','"accessToken"','"refreshToken"','"apiKey"','"ciphertext"'])
 shutil.copyfile(source,folder/name);suites.append({'file':name,'version':data['version'],'checks':data.get('count',len(data['checks']))})
shutil.copyfile(ROOT/'docs/pipe-assistant-wecom-20261121.md',OUT/'企业微信与模型联调说明.md')
shutil.copyfile(ROOT/'docs/pipe-erp-requirements-audit-20261121.md',FULL/'需求核对与验收.md')
video=json.loads((OUT/'视频验证.json').read_text('utf8'));player=json.loads((OUT/'播放器验证.json').read_text('utf8'));assert video['decode']=='passed' and not player['errors']
readme=['# 本轮验收记录','',f'当前运行版本：{state["version"]}；本地入口 http://localhost:8190/pipe/workbench 。','',
 '业务助手补充视频录于demo.17，3分42秒，6章11段；当前补丁保留其办理流程。完整需求视频为14分49秒、15章48段。均为实际系统录屏、演示数据、中文合成配音。','',
 '| 验收内容 | 版本 | 检查数 |','| --- | --- | --- |']
for suite in suites:readme.append('| '+suite['file']+' | '+suite['version']+' | '+str(suite['checks'])+' |')
readme += ['', '另有34项后端测试、前端类型检查与生产构建通过；53个后端及30个前端文件可从锁定上游和有序补丁重建。套件间含重叠场景，检查数量不代表独立需求数量。','',
 '真实验证包括：查询权限、隐藏考试成绩、工资试算落库、拜访归档、重复确认与过期拒绝、本地模型文本理解、五类试题生成与两人作答、原生生产工资链路、离线语音转写、浏览器兼容、知识库权限。','',
 '企业微信企业和应用双签名的客户端调用使用协议fixture；签名算法通过独立SHA1向量校验，录音转换使用本地合成音频。尚未使用客户企业微信凭据或客户手机实测，不计作真实外部接入。外部语言模型协议用HTTP响应fixture校验；本地模型为真实调用。','',
 '待提供：企业微信CorpID、AgentId、两个测试UserID与系统账号对应、HTTPS可信域名与出口可信IP、厂区坐标/半径/坐标来源及测试手机。Secret由管理员在系统配置页输入。','',
 '指定Qwen3-1.7B-Instruct-DPO-RAG仍需准确仓库链接或本地权重路径；当前使用真实名称Qwen3-4B-Instruct量化版，不标记为指定模型。','',
 '升级前数据库与安装状态的恢复备份保留在本机instance/backups目录；演示交付不包含数据库、登录账号或密钥。']
(OUT/'验收记录.md').write_text('\n'.join(readme)+'\n','utf8')
(OUT/'验收索引.json').write_text(json.dumps({'runtimeVersion':state['version'],'suites':suites,'backendTests':34,'sourceFiles':{'backend':53,'frontend':30},'videoVersion':video['version'],'videoSeconds':video['durationSeconds'],'externalStatus':'Customer credentials and actual phones pending'},ensure_ascii=False,indent=2),'utf8')
for target in [OUT,FULL]:
 hashes={p.relative_to(target).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(target.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.json'}
 (target/'SHA256SUMS.json').write_text(json.dumps(hashes,ensure_ascii=False,indent=2),'utf8')
print('Packaged sanitized evidence, implementation notes and SHA256 manifests for '+state['version'])
