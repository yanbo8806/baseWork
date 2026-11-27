import sys,json,importlib.util
from work_api import ROOT
version=sys.argv[1] if len(sys.argv)>1 else '2026.11.26.1';release=ROOT/('deliverables/work-appliance-'+version);sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');_,manifest=manage.checked_release(release);cmd=manage.command(folder,state,__import__('pathlib').Path(state['release']));active=manage.sql(cmd,"SELECT (SELECT COUNT(*) FROM work_ai_studio_run WHERE status IN ('RUNNING','QUEUED'))+(SELECT COUNT(*) FROM work_workspace_report WHERE status IN ('RUNNING','QUEUED'))")
if active!='0':raise RuntimeError('Active tasks must finish before upgrade')
spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer);installer.apply_configuration(folder,state);manage.upgrade(folder,state,release,manifest);manage.run(manage.command(folder,state,release)+['exec','-T','web','nginx','-s','reload']);print('Reviewed independent edition healthy',flush=True)
