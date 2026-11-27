"""Create a source-based standalone demo kit with optional local model, never customer state."""
import argparse
import json
from pathlib import Path
import shutil
import hashlib
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=ROOT/'deliverables/maxkb-demo-20261123/standalone')
parser.add_argument('--include-model',action='store_true')
args=parser.parse_args();destination=args.output.resolve()
if (destination/'instance').exists():raise SystemExit('Output contains runtime instance data; choose a clean release directory.')
destination.mkdir(parents=True,exist_ok=True)
(destination/'.gitignore').write_text('instance/\nmodels/*.gguf\n__pycache__/\n',encoding='utf-8')
source=ROOT/'extensions/maxkb-demo'
shutil.copytree(source,destination/'source',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
shutil.copy2(source/'standalone-manage.py',destination/'manage.py')
(destination/'START.cmd').write_text('@echo off\ncd /d "%~dp0"\npython manage.py start\npause\n',encoding='ascii')
(destination/'STOP.cmd').write_text('@echo off\ncd /d "%~dp0"\npython manage.py stop\npause\n',encoding='ascii')
shutil.copy2(ROOT/'.runtime/research/maxkb-source/MaxKB-2.10.10-lts/LICENSE',destination/'MAXKB-LICENSE')
if args.include_model:
    model=ROOT/'.runtime/models/qwen3-4b-instruct-q4km.gguf'
    (destination/'models').mkdir(exist_ok=True)
    target=destination/'models'/model.name
    if not target.exists():shutil.copy2(model,target)
    digest=hashlib.file_digest(model.open('rb'),'sha256').hexdigest()
    (destination/'models/source.json').write_text(json.dumps({'model':'Qwen3-4B-Instruct-2507 Q4_K_M','license':'Apache-2.0','file':model.name,'sha256':digest,'upstream':'https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507'},indent=2),encoding='utf-8')
(destination/'README.md').write_text('''**Work AI 独立演示包**

此包不依赖 Work 的 Java 服务、MySQL、账号或网络。要求 Docker Compose、Python 3.11+。默认仅监听本机。首次启动按固定摘要下载 MaxKB 和模型服务镜像，需要网络与足够磁盘空间。模型文件另附或用 --model-file 指定。

运行：python manage.py start 。Windows 也可双击 START.cmd。

入口：http://localhost:8188/work-demo/ 。管理员账号和随机密码保存在 instance/private-config.json。请勿把 instance 目录发给其他客户。

停止：python manage.py stop 或 STOP.cmd。查看状态：python manage.py status 。停止不会删除数据卷。

模板包括知识问答、经营材料分析、客户拜访整理；知识资料为虚构演示内容。进入“搭建与管理”可查看知识、调整模型、复制应用、编辑工作流并发布。独立版整理草稿，不自动连接现有 CRM。

新增采购预算、售后响应、培训教练和质量复核四个复杂智能体，以及 5 个工具、2 个子工作流、2 个 Skill、2 个 MCP、2 个数据源。演示 MCP 在独立 examples 容器内提供虚构数据。可在原生工具列表中查看和修改。Skill 首轮运行较慢，请等待完成。

运行时使用本地 Qwen3 4B 模型，质量和速度取决于设备。建议至少 16GB 可用内存；模板与知识保存在独立实例中。品牌素材位于 source/assets，修改后重建。本包为演示版，尚未实现商业授权、计费、自动升级/灾备平台。

引擎为 MaxKB v2.10.10-lts，GPLv3；对应上游源码：https://github.com/1Panel-dev/MaxKB/tree/5290738e7fe8bea2ce42d7c173e8f04604af595d 。定制叠加源码位于 source/，原版权和许可保留。Qwen3 模型为 Apache-2.0。正式发行按最终范围完善来源及许可材料。
''',encoding='utf-8')
print('Standalone demo kit ready:',destination)
