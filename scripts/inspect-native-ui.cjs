const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('fs')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true})
 const page=await browser.newPage({viewport:{width:1480,height:960}}),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('response',async r=>{if(r.url().includes('/admin-api/'))try{const v=await r.json();if(v.code)errors.push(r.url()+': '+v.msg)}catch{}})
 await page.goto('http://localhost:8080',{waitUntil:'domcontentloaded'})
 await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
 await page.getByRole('button',{name:'登录',exact:true}).click()
 await page.waitForURL('**/index',{timeout:45000})
 await page.getByText('已审核订单金额',{exact:true}).waitFor({timeout:45000})
 await page.waitForTimeout(500)
 const routes=['/work-ai','/ai1/session?agentId=5','/ai1/knowledge','/work-iot','/iot/device/detail/1','/iot/rule/scene','/iot/operation/ota/firmware']
 for(let i=0;i<routes.length;i++){
  const route=routes[i]
  await page.goto('http://localhost:8080'+route,{waitUntil:'domcontentloaded',timeout:45000})
  await page.waitForTimeout(route==='/work-iot'?8000:1800)
  await page.screenshot({path:'.runtime/native-ui-'+i+'.png',fullPage:true})
  console.log('PAGE',route,(await page.locator('body').innerText()).slice(-2200))
 }
 await page.context().storageState({path:'.runtime/native-browser-session.json'})
 fs.writeFileSync('.runtime/native-ui-errors.json',JSON.stringify(errors,null,2))
 console.log('ERRORS',JSON.stringify(errors));await browser.close()
})().catch(e=>{console.error(e);process.exit(1)})
