"""Superset 6.1.0 attempts to save computed colors while viewing. Only editors may persist them."""
from pathlib import Path
needle='let e4=()=>(e,t)=>j(function*(){let{dashboardInfo:{id:r,metadata:n},dashboardState:{labelsColorMapMustSync:a,sharedLabelsColorsMustSync:o}}=t();'
replacement='let e4=()=>(e,t)=>j(function*(){if(!t().dashboardInfo.dash_edit_perm)return;let{dashboardInfo:{id:r,metadata:n},dashboardState:{labelsColorMapMustSync:a,sharedLabelsColorsMustSync:o}}=t();'
changed=0
for file in Path('/app/superset/static/assets').glob('*.js'):
 text=file.read_text()
 if needle in text:file.write_text(text.replace(needle,replacement));changed+=1
 elif replacement in text:changed+=1
if changed!=1:raise RuntimeError('Pinned dashboard color synchronization changed; review upstream before applying')
print('Only editors persist computed dashboard colors; viewer chart queries unchanged.')
