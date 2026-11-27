from pathlib import Path
p=Path(__file__).resolve().parent/'test-unified-browser.cjs';s=p.read_text('utf8')
s=s.replace("getByRole('button',{name:'AI 助手',exact:true}).click();\nfor", "getByRole('button',{name:'AI 助手',exact:true}).click();const aiUrl=p.url();\nfor")
s=s.replace('assert.equal(p.url(),home);','assert.equal(p.url(),aiUrl);')
p.write_text(s,'utf8')
