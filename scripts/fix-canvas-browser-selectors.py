from pathlib import Path
p=Path(__file__).resolve().parent/'canvas-browser.cjs';s=p.read_text('utf8').replace("filter({has:d.getByText(label,{exact:true})})", "filter({has:page.getByText(label,{exact:true})})")
for field in ['current_grade','certificate']:
 s=s.replace("page.locator('#wf-"+field+"').click()", "page.locator('.el-select').filter({has:page.locator('#wf-"+field+"')}).click()")
s=s.replace("page.getByRole('radio',{name:'P4',exact:true}).check()", "page.locator('label.el-radio').filter({hasText:'P4'}).click()")
s=s.replace("page.getByRole('checkbox',{name:'数据分析',exact:true}).check()", "page.locator('label.el-checkbox').filter({hasText:'数据分析'}).click()")
s=s.replace("filter({hasText:'需要加急'}).getByRole('switch').click()", "filter({hasText:'需要加急'}).locator('.el-switch').click()")
s=s.replace("await page.locator('input[type=file]').setInputFiles({name:'岗位资格证明.md'", "const uploadResponse=page.waitForResponse(r=>r.url().endsWith('/attachments')&&r.request().method()==='POST');await page.locator('input[type=file]').setInputFiles({name:'岗位资格证明.md'")
s=s.replace("await page.getByText('岗位资格证明.md',{exact:true}).waitFor();", "const uploaded=await(await uploadResponse).json();assert.equal(uploaded.code,0,uploaded.msg);console.log('Attachment response',uploaded.data);await page.getByText(uploaded.data.title,{exact:true}).waitFor();")
s=s.replace('(await editor.inputValue())','(await editor.innerText())')
p.write_text(s,'utf8')
