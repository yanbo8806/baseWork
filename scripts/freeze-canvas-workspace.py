from pathlib import Path
p=Path(__file__).resolve().parent/'freeze-unified-workspace.py'
s=p.read_text('utf8').replace("'2026.11.26.4'","'2026.11.26.7'").replace("old=ROOT/'deliverables/work-appliance-2026.11.26.3'","old=ROOT/'deliverables/work-appliance-2026.11.26.6'").replace("web-unified-final-dist","web-canvas-v7-dist").replace("docs/unified-workspace-20261126.md","docs/inline-workspace-20261126.md").replace("'UNIFIED-WORKSPACE.md'","'INLINE-WORKSPACE.md'")
exec(compile(s,str(p),'exec'))
