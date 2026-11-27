from pathlib import Path
import json,sys,importlib.util,subprocess
from work_api import ROOT
release=ROOT/'deliverables/work-appliance-2026.11.25.6';sys.path.insert(0,str(release));import manage
folder,state=manage.load_install(ROOT/'.runtime/appliance/isolated-install-20261125');_,manifest=manage.checked_release(release)
state['modules']=sorted(set(state['modules'])|{'ai-studio'});manage.save(folder/'installation.json',state)
spec=importlib.util.spec_from_file_location('installer',release/'install-appliance.py');installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)
# The new overlay references the new release before any service recreation.
installer.apply_configuration(folder,state)
cmd=manage.command(folder,state,release);manage.run(cmd+['up','-d','--no-deps','maxkb','examples']);print('Dedicated offline AI engine starting',flush=True)
manage.upgrade(folder,state,release,manifest);print('Core upgrade completed',flush=True)
folder,state=manage.load_install(folder);installer.start_tools(folder,state);print('Independent AI workspace configured',flush=True)
