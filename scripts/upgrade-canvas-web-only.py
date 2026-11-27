"""Activate an immutable frontend fix only after proving server schema/images are identical."""
import json,sys,hashlib,subprocess
from pathlib import Path
from work_api import ROOT
release=ROOT/'deliverables/work-appliance-2026.11.26.7';sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');old=Path(state['release']);_,new=manage.checked_release(release);previous=json.loads((old/'release.json').read_text('utf8'))
assert previous['files']['api/app.jar']==new['files']['api/app.jar']
assert previous['migrations']==new['migrations']
assert previous['appliance']['images']==new['appliance']['images']
state.update(previousRelease=str(old),release=str(release),version=new['version'])
cmd=manage.command(folder,state,release);manage.run(cmd+['up','-d','--no-deps','web']);manage.run(cmd+['exec','-T','web','nginx','-s','reload']);state['status']='ready';manage.save(folder/'installation.json',state)
print('Independent frontend updated; identical backend stayed running')
