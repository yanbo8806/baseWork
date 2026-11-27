from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'scripts/canvas-video-story.json';s=json.loads(p.read_text('utf8'));c=next(c for c in s['chapters'] if c['id']=='flowreview');c['label']='另一笔资格申请 · 同一审批流程';c['text']='再看另一笔符合资格的员工申请。负责人查看核对结果和具体变更计划，从 P 三调整到 P 四。AI 提供解释和建议，最终由有权限的人明确批准，系统才继续更新业务档案。';p.write_text(json.dumps(s,ensure_ascii=False,indent=2),'utf8')
p=ROOT/'scripts/assemble-canvas-video.py';s=p.read_text('utf8').replace('scale=1728:886,fps=25', 'scale=1728:886:force_original_aspect_ratio=decrease,pad=1728:886:(ow-iw)/2:(oh-ih)/2:color=0x0c1c2a,fps=25');p.write_text(s,'utf8')
print('Preserve screen aspect ratio and label the second real approval example')
