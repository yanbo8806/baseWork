"""Publish the reviewed capability catalog into the backend classpath."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
source = root / 'deploy/modules.json'
catalog = json.loads(source.read_text('utf8'))
codes = {item['code'] for item in catalog['modules']}
assert len(codes) == len(catalog['modules'])
assert all(set(item['dependencies']) <= codes for item in catalog['modules'])
destination = root / 'app/yudao/yudao-server/src/main/resources/work-modules.json'
destination.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', 'utf8', newline='\n')
print('Synced', len(codes), 'capability definitions')
screens=root/'extensions/screen-kit/safety-products.json'
if screens.is_file():
    definitions=json.loads(screens.read_text('utf8'))
    assert set(definitions['products'])=={'fire-v1','geology-v1','government-v1'}
    (destination.parent/'work-safety-products.json').write_text(json.dumps(definitions,ensure_ascii=False,indent=2)+'\n','utf8',newline='\n')
    print('Synced safety-screen product contracts')
