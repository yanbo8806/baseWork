const{chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'msedge',headless:true}),p=await b.newPage({viewport:{width:1450,height:980}}),outbound=[]
 try{
  await p.goto('http://localhost:8080/t/1/login');await p.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password);await p.getByRole('button',{name:'登录',exact:true}).click();await p.waitForURL(u=>!u.pathname.endsWith('/login'),{timeout:35000})
  await p.route('**/admin-api/work/ocr/jobs/*',async route=>{
   if(route.request().method()!=='GET'||route.request().url().includes('/download/'))return route.continue()
   const response=await route.fetch(),body=await response.json()
   if(body.data?.result)body.data.result.markdown='<h2>不可信文档预览测试</h2><img src="https://ocr-test.invalid/track" onerror="window.__ocrXss=1"><script>window.__ocrXss=2</script><a href="https://ocr-test.invalid/secret">链接</a><table><tr><td>正常单元格</td></tr></table><style>body{display:none}</style>'
   await route.fulfill({response,json:body})
  })
  p.on('request',r=>{if(r.url().includes('ocr-test.invalid'))outbound.push(r.url())})
  await p.goto('http://localhost:8080/t/1/ai1/ocr');await p.getByRole('heading',{name:'图片与资料整理',exact:true}).waitFor();await p.locator('.ocr-history>button').filter({hasText:'已完成'}).first().click();await p.locator('.markdown-result').getByText('正常单元格').waitFor()
  assert.equal(await p.locator('.markdown-result img,.markdown-result script,.markdown-result a,.markdown-result style').count(),0)
  assert.equal(await p.evaluate(()=>window.__ocrXss),undefined);assert.equal(outbound.length,0)
  fs.writeFileSync('.runtime/ocr-preview-security.json',JSON.stringify({passed:true,blocked:['scripts','event-handlers','external-images','external-links','styles']},null,2));console.log('PASS OCR preview blocks scripts, remote media and links while retaining tables')
 }finally{await b.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)})
