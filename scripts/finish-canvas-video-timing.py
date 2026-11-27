from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];p=ROOT/'scripts/assemble-canvas-video.py';s=p.read_text('utf8').replace("max(0.15,min(1.7,(length-1.0)/r['duration']))", "max(0.15,min(4.5,(length-1.0)/r['duration']))")
p.write_text(s,'utf8')
