from pathlib import Path
import json
root=Path('.runtime/appliance/video-20261126');p=root/'recording.json';r=json.loads(p.read_text('utf8'))
r['shots']['database']={'video':str((root/'raw/page@9509b0ae1c170e2875768eec42ff6d88.webm').resolve()),'offset':9.799,'duration':15.771,'frame':str((root/'database.png').resolve())}
assert 'sources' in r['shots'];p.write_text(json.dumps(r,ensure_ascii=False,indent=2),'utf8')
p=Path('scripts/assemble-appliance-introduction.py');t=p.read_text('utf8').replace(chr(92)*2+'n',chr(92)+'n');p.write_text(t,'utf8')
print('Merged actual database recording and prepared assembly')
