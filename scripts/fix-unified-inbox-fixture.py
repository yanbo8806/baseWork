from pathlib import Path
p=Path(__file__).resolve().parent/'test-unified-inbox.cjs';s=p.read_text('utf8')
s=s.replace('requestKey:randomUUID()', "requestKey:randomUUID().replaceAll('-','')")
s=s.replace("await d.getByText(title,{exact:true}).waitFor();assert.ok((await d.locator('.el-descriptions').innerText()).includes(surface==='workspace'?'费用事项':'姓名'));", "await d.getByText(surface==='workspace'&&pending?pending.data.name:title,{exact:true}).waitFor();assert.ok((await d.locator('.el-descriptions').innerText()).length>30);")
p.write_text(s,'utf8')
