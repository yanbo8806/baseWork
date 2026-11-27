import sys,importlib.util,json
from work_api import ROOT
release=ROOT/'deliverables/work-appliance-2026.11.25.7';sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');_,manifest=manage.checked_release(release)
spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
installer.apply_configuration(folder,state);cmd=manage.command(folder,state,release)
if '--gateway-only' in sys.argv:
 manage.run(cmd+['up','-d','--no-deps','web']);manage.run(cmd+['exec','-T','web','nginx','-s','reload']);print('Dedicated AI designer gateway ready',flush=True)
else:
 active=manage.sql(cmd,"SELECT (SELECT COUNT(*) FROM work_ai_studio_run WHERE status IN ('RUNNING','QUEUED'))+(SELECT COUNT(*) FROM work_workspace_report WHERE status IN ('RUNNING','QUEUED'))")
 if active!='0':raise RuntimeError('Active AI work must finish before final upgrade')
 manage.upgrade(folder,state,release,manifest);print('Final independent business edition deployed',flush=True)
