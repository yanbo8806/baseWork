"""Inspect deliverable links, source provenance and accidental runtime-secret inclusion."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
kit=ROOT/'deliverables/maxkb-demo-20261123/standalone'
assert not (kit/'instance').exists(),'Runtime data must not be included in release'
values=[]
for edition in ('standalone','integrated'):
    private=json.loads((ROOT/f'.runtime/maxkb/{edition}-private.json').read_text(encoding='utf-8'))
    values.extend(str(private[k]) for k in ('adminPassword','bridgeSecret','dbPassword','redisPassword','taskSecret'))
connector=ROOT/'.runtime/lowcode-connector-private.json'
if connector.exists():values.append(json.loads(connector.read_text(encoding='utf-8'))['key'])
scanned=0
for folder in (kit,ROOT/'extensions/maxkb-demo'):
    for path in folder.rglob('*'):
        if path.is_file() and path.suffix in ('.py','.md','.json','.html','.js','.yaml','.ps1'):
            content=path.read_text(encoding='utf-8')
            assert not any(value in content for value in values),'Runtime credential in '+str(path)
            scanned+=1
for target in re.findall(r'\]\((E:/[^)]+)\)',(ROOT/'docs/maxkb-demo-delivery.md').read_text(encoding='utf-8')):
    assert Path(target).is_file(),'Missing documentation link: '+target
files=[*list((ROOT/'extensions/maxkb-demo').rglob('*.py')),*list((ROOT/'extensions/maxkb-demo').rglob('*.js')),
    ROOT/'extensions/maxkb-demo/Dockerfile',ROOT/'deploy/compose.maxkb.yaml',ROOT/'deploy/mysql/83-ai-studio.sql',ROOT/'deploy/mysql/84-ai-studio-root-route.sql',
    ROOT/'patches/maxkb-backend.patch',ROOT/'patches/maxkb-frontend.patch']
result={'date':'2026-11-23','scope':'Local demo implementation and live verification; no external deployment',
 'text_files_scanned_for_runtime_credentials':scanned,'sources':[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files],
 'verification':{name:json.loads((ROOT/f'.runtime/maxkb/{name}.json').read_text(encoding='utf-8')) for name in ('platform-verification','boundary-verification','platform-ui-verification','standalone-ui-verification')},
 'ai1_tool_session':json.loads((ROOT/'.runtime/maxkb/expert-verification.json').read_text(encoding='utf-8'))['sessionId'],
 'standalone_kit_answer':json.loads((ROOT/'.runtime/maxkb/kit-engine-probe.json').read_text(encoding='utf-8'))['answer'],
 'restart':json.loads((ROOT/'.runtime/maxkb/restart-verification.json').read_text(encoding='utf-8'))}
for name in ('sso-protocol-verification','sso-ui-verification'):
    path=ROOT/f'.runtime/maxkb/{name}.json'
    if path.exists():result['verification'][name]=json.loads(path.read_text(encoding='utf-8'))
(ROOT/'.runtime/maxkb/delivery-verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Validated documentation links, source hashes and',scanned,'text files without runtime credentials.')
