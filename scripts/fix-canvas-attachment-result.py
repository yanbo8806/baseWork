from pathlib import Path
p=Path(__file__).resolve().parents[1]/'app/yudao-ui-admin-vue3/src/views/work/appliance/PortalRuntime.vue';s=p.read_text('utf8')
old="files.value.push(await request.upload({url:base+'/attachments',data}))"
assert old in s
s=s.replace(old,"const uploaded=await request.upload({url:base+'/attachments',data});files.value.push(uploaded.data)")
p.write_text(s,'utf8')
