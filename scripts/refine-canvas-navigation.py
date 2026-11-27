from pathlib import Path
p=Path(__file__).resolve().parents[1]/'app/yudao-ui-admin-vue3/src/views/work/appliance/index.vue';s=p.read_text('utf8')
s=s.replace("watch(tab,v=>{visited.value.add(v);if(!['apps','journey'].includes(v))router.replace({path:'/workspace/home',query:{...route.query,tool:v}})})", "watch(tab,v=>{visited.value.add(v);const query={...route.query};if(v==='apps')delete query.tool;else query.tool=v;router.replace({path:'/workspace/home',query})})")
s=s.replace("if(q.tool)tab.value=String(q.tool)", "if(q.tool)tab.value=String(q.tool)")
p.write_text(s,'utf8')
