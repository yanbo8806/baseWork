// Development visual capture only; product responses use explicitly labeled fixtures.
const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs')
;(async()=>{
 const {createSafetyDemo}=await import('../extensions/screen-kit/safety-data.mjs')
 const payload=createSafetyDemo('government-v1'),account=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json','utf8')).admin
 const browser=await chromium.launch({channel:'msedge',headless:true})
 const page=await browser.newPage({viewport:{width:1672,height:941}}),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const folder='.runtime/government-screen/qa';fs.mkdirSync(folder,{recursive:true})
 try{
   await page.goto('http://localhost:5182/t/1/login',{timeout:60000})
   await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
   await page.locator('input[type=password]:visible').fill(account.password)
   await page.getByRole('button',{name:'登录',exact:true}).click()
   await page.waitForURL(u=>!u.pathname.endsWith('/login'),{timeout:60000})
   await page.route('**/admin-api/work/screen-instances/**',async route=>{
     const url=new URL(route.request().url());
     if(url.pathname.endsWith('/capabilities'))return route.fulfill({json:{code:0,data:{product:'government-v1',schema:payload.schema,maxPayloadBytes:262144,permissions:{create:true,update:true}}}})
     if(url.pathname.endsWith('/government-visual-fixture'))return route.fulfill({json:{code:0,data:{id:'government-visual-fixture',name:'数字政府视觉夹具',product:'government-v1',dataKind:'demo',lifecycle:'draft',revision:1,payload,actions:{update:true}}}})
     return route.continue()
   })
   await page.goto('http://localhost:5182/t/1/report/government-screen?instance=government-visual-fixture',{timeout:60000})
   await page.getByTestId('government-v1-screen').waitFor()
   await page.waitForFunction(()=>document.querySelector('.safety-data-badge')?.textContent.includes('v1'))
   await page.evaluate(()=>window.__img2codeFreeze())
   await page.screenshot({path:folder+'/dev.png'})
   await page.locator('.government-header').screenshot({path:folder+'/dev-header.png'})
   await page.locator('.government-scene-host').screenshot({path:folder+'/dev-city.png'})
   console.log(JSON.stringify({errors,mode:'development fixture',screenshot:folder+'/dev.png'}))
   if(errors.length)process.exitCode=1
 }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1})
