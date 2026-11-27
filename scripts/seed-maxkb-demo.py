"""Install isolated fictional apps using container-local native services."""
import json
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for edition in ('standalone','integrated'):
    private=json.loads((ROOT/f'.runtime/maxkb/{edition}-private.json').read_text('utf-8'))
    private['refreshTemplates']='--refresh-templates' in sys.argv
    container=f'work-maxkb-demo-{edition}-1'
    subprocess.run(['docker','cp',str(ROOT/'extensions/maxkb-demo/seed.py'),container+':/opt/work-demo/seed.py'],check=True,capture_output=True)
    result=subprocess.run(['docker','exec','-i',container,'python','/opt/work-demo/seed.py'],input=json.dumps(private).encode(),capture_output=True)
    output=result.stdout.decode('utf-8',errors='replace')
    (ROOT/f'.runtime/maxkb/{edition}-seed.log').write_text(output+result.stderr.decode('utf-8',errors='replace'),encoding='utf-8')
    if result.returncode:
        print(output[-2500:]);print(result.stderr.decode('utf-8',errors='replace')[-4000:]);raise SystemExit(result.returncode)
    print(edition,output[-1800:])
