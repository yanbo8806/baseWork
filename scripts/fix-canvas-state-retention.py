from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];p=ROOT/'app/yudao-ui-admin-vue3/src/views/work/appliance/index.vue';s=p.read_text('utf8')
old="watch(tab,v=>{visited.value.add(v);const query={...route.query};if(v==='apps')delete query.tool;else query.tool=v;router.replace({path:'/workspace/home',query})})"
assert old in s;s=s.replace(old,"watch(tab,v=>visited.value.add(v))");p.write_text(s,'utf8')
for name in ['publish-canvas-web.ps1','freeze-canvas-workspace.py']:
 p=ROOT/'scripts'/name;s=p.read_text('utf8').replace('web-canvas-release-dist','web-canvas-v6-dist');p.write_text(s,'utf8')
print('Tool switches preserve the existing route instance and native editors')
