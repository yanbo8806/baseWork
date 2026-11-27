"""Remove the bundled telemetry pixel from the pinned Superset 6.1.0 image for offline use."""
from pathlib import Path
changed=0
for file in Path('/app/superset/static/assets').glob('*.js'):
    source=file.read_text()
    needle='https://apachesuperset.gateway.scarf.sh/pixel/'
    if needle not in source:continue
    at=source.index(needle)
    start=source.rfind('let ',0,at)
    end=source.find('};',at)
    fragment=source[start:end]
    if start<0 or end<0 or len(fragment)>500 or 'width:0,height:0,alt:""' not in fragment:
        raise RuntimeError('Telemetry asset changed; review upstream before updating')
    source=source[:start]+'return null'+source[end:]
    file.write_text(source);changed+=1
if changed!=1:raise RuntimeError('Expected exactly one telemetry component')
print('Disabled bundled telemetry component for offline Work deployment')
