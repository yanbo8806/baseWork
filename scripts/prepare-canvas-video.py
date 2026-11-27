from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/render-appliance-video-narration.ps1').read_text('utf8').replace('appliance-video-story.json','canvas-video-story.json').replace('.runtime/appliance/video-20261126/audio','.runtime/appliance/canvas-video/audio')
(ROOT/'scripts/render-canvas-narration.ps1').write_text(s,'utf8')
s=(ROOT/'scripts/assemble-appliance-introduction.py').read_text('utf8').replace(".runtime/appliance/video-20261126",".runtime/appliance/canvas-video").replace("Work一体机客户演示-20261126","Work统一工作台完整业务演示-20261126").replace("appliance-video-story.json","canvas-video-story.json").replace("'Work一体机-客户演示介绍.mp4'","'Work统一工作台-完整业务演示.mp4'").replace('Work一体机-客户演示介绍.mp4','Work统一工作台-完整业务演示.mp4')
s=s.replace("min(1.7,max(1,(length-2.0)/r['duration']))","max(0.15,min(1.7,(length-1.0)/r['duration']))")
s=s.replace('Work 企业开发与数据分析一体机','Work 统一业务工作台').replace('本地开发 · 业务核对 · 数据分析 · 规范报告','开发发布 · 员工使用 · 数据分析 · 审批报告')
(ROOT/'scripts/assemble-canvas-video.py').write_text(s,'utf8')
print('Video narration and assembly scripts prepared')
