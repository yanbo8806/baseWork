/** Read-only browser regression: shared decoration must not cross the subtitle line box. */
const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs'),assert=require('node:assert/strict')
const target=process.env.SAFETY_QA_TARGET||'standalone'
const origin=process.env.SAFETY_HEADER_ORIGIN||(target==='saas'?'http://localhost:8080':'http://localhost:8180')
const stored=JSON.parse(fs.readFileSync(target==='saas'?'.runtime/demo-accounts.json':'.runtime/standalone/acceptance-account.json','utf8'))
const account=target==='saas'?stored.admin:stored
const folder='.runtime/safety-screens/header-fix'
fs.mkdirSync(folder,{recursive:true})
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true})
 const context=await browser.newContext({viewport:{width:1672,height:941}}),page=await context.newPage(),checks=[],errors=[]
 page.on('pageerror',error=>errors.push(error.message))
 try{
  await page.goto(origin+(target==='saas'?'/t/1':'')+'/login',{timeout:60000})
  await page.locator('input[type=password]:visible').waitFor()
  await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
  await page.locator('input[type=password]:visible').fill(account.password)
  await page.getByRole('button',{name:'登录',exact:true}).click()
  await page.waitForURL(url=>!url.pathname.endsWith('/login'),{timeout:60000})
  for(const kind of ['fire','geology']){
   const receipt=JSON.parse(fs.readFileSync('.runtime/safety-screens/'+target+'-'+kind+'.json','utf8'))
   const url=new URL(receipt.url);url.host=new URL(origin).host
   await page.goto(url.href,{timeout:60000})
   await page.getByTestId(kind+'-v1-screen').waitFor()
   await page.waitForFunction(()=>document.querySelector('.safety-data-badge')?.textContent.includes('v1'))
   if(kind==='geology')await page.waitForSelector('[data-scene-ready=true]')
   await page.evaluate(()=>window.__img2codeFreeze())
   for(const size of [{width:1672,height:941},{width:1366,height:768},{width:1920,height:1080}]){
    await page.setViewportSize(size);await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
    const measurement=await page.evaluate(()=>{
      const title=document.querySelector('.safety-title p'),range=document.createRange();range.selectNodeContents(title)
      const box=range.getBoundingClientRect(),violations=[]
      for(const path of document.querySelectorAll('.header-decoration path[stroke]')){
        const style=getComputedStyle(path)
        if(style.display==='none'||style.visibility==='hidden'||Number(style.opacity)===0)continue
        const matrix=path.getScreenCTM();if(!matrix)continue
        const length=path.getTotalLength()
        for(let distance=0;distance<=length;distance+=.75){const point=path.getPointAtLength(distance),mapped=new DOMPoint(point.x,point.y).matrixTransform(matrix)
          if(mapped.x>box.left&&mapped.x<box.right&&mapped.y>box.top&&mapped.y<box.bottom){violations.push({x:mapped.x,y:mapped.y});break}
        }
      }
      return {text:title.textContent,box:{x:box.x,y:box.y,width:box.width,height:box.height},violations}
    })
    assert.equal(measurement.violations.length,0,kind+' subtitle intersects decoration at '+size.width)
    checks.push({product:kind,width:size.width,...measurement})
    console.log('PASS',target,kind,size.width,'subtitle has no intersecting decorative stroke')
    if(size.width===1672){await page.locator('.safety-header').screenshot({path:folder+'/'+target+'-'+kind+'-header.png'});await page.screenshot({path:folder+'/'+target+'-'+kind+'-full.png'})}
   }
   await page.setViewportSize({width:1672,height:941})
  }
  assert.deepEqual(errors,[])
 }finally{
  fs.writeFileSync(folder+'/'+target+'-verification.json',JSON.stringify({origin,checks,errors},null,2));await browser.close()
 }
})().catch(error=>{console.error(error.stack);process.exitCode=1})
