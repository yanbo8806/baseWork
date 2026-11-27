// Same release files, real SaaS-mode backend on isolated QA DB; no live SaaS writes.
const { chromium }=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs'),assert=require('node:assert/strict')
const folder='.runtime/standalone',origin='http://localhost:8182',apiOrigin='http://127.0.0.1:48182'
const account=JSON.parse(fs.readFileSync(folder+'/customers/fresh-final/bootstrap-admin.json','utf8'))
;(async()=>{
  const browser=await chromium.launch({channel:'msedge',headless:true})
  const context=await browser.newContext({viewport:{width:1440,height:1000}})
  const page=await context.newPage(),checks=[],errors=[]
  const check=(label,ok=true)=>{assert.ok(ok,label);checks.push(label);console.log('PASS',label)}
  page.on('pageerror',e=>errors.push(e.message))
  await page.route('**/admin-api/**',async route=>{
    const request=route.request(),url=new URL(request.url())
    const result=await context.request.fetch(apiOrigin+url.pathname+url.search,{method:request.method(),headers:request.headers(),data:request.postDataBuffer()||undefined})
    await route.fulfill({response:result})
  })
  try{
    const policy=await(await context.request.get(apiOrigin+'/admin-api/work/deployment')).json()
    check('Identical backend artifact supports SaaS runtime policy',policy.code===0&&policy.data.mode==='saas')
    await page.goto(origin+'/t/10001/login')
    await page.getByText('企业名称',{exact:true}).waitFor()
    check('Identical frontend retains SaaS enterprise selector and tenant-prefixed URLs',new URL(page.url()).pathname==='/t/10001/login')
    await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button',{name:'登录',exact:true}).click()
    await page.waitForURL(u=>!u.pathname.endsWith('/login'),{timeout:60000})
    await page.getByText('已开通能力',{exact:true}).waitFor()
    check('SaaS authentication and module navigation still work',new URL(page.url()).pathname.startsWith('/t/10001/'))
    await page.goto(origin+'/t/10001/screen/instances')
    await page.getByTestId('screen-management').waitFor()
    check('Same screen-management code works under SaaS mode')
    const discovery=await(await context.request.get(apiOrigin+'/admin-api/system/tenant/simple-list')).json()
    check('SaaS tenant discovery is not blocked by the standalone gate',discovery.code===0)
    await page.screenshot({path:folder+'/saas-compatibility.png',fullPage:true})
    check('No SaaS browser exceptions',errors.length===0)
    fs.writeFileSync(folder+'/saas-compatibility.json',JSON.stringify({checks,errors,source:'same immutable release; browser API proxy to isolated SaaS-mode backend'},null,2))
  }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1})
