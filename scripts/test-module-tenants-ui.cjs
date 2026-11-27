const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs'),assert=require('node:assert/strict')
;(async()=>{
 const tenants=JSON.parse(fs.readFileSync('.runtime/module-tenants.json')).tenants
 const browser=await chromium.launch({channel:'msedge',headless:true}),context=await browser.newContext({viewport:{width:1500,height:1050}}),checks=[],errors=[],pages=[]
 const check=(name,ok=true)=>{assert.ok(ok,name);checks.push(name);console.log('PASS',name)}
 try{
  for(const tenant of tenants){
   const page=await context.newPage();pages.push(page);page.on('pageerror',e=>errors.push({tenant:tenant.code,error:e.message}))
   await page.goto('http://localhost:8080/t/'+tenant.id+'/login')
   await page.locator('.login-form input').nth(1).fill(tenant.username)
   await page.locator('input[type=password]:visible').fill(tenant.password)
   await page.getByRole('button',{name:'登录',exact:true}).click()
   await page.getByText('已开通能力',{exact:true}).waitFor({timeout:30000})
   const modules=await page.locator('.module-grid strong').allTextContents()
   const expected={mall:['商城','会员中心','支付管理'],ai:['AI 数字专家','AI 工作流与创作'],report:['报表与大屏']}[tenant.code]
   check(tenant.code+' homepage contains its subscribed modules',JSON.stringify(modules.sort())===JSON.stringify(expected.sort()))
   check(tenant.code+' has no unauthorized CRM dashboard request or error',!await page.getByText('经营数据读取失败，请稍后刷新',{exact:true}).count())
   await page.screenshot({path:'.runtime/module-tenant-'+tenant.code+'.png',fullPage:true,animations:'disabled'})
   if(tenant.code==='mall'){
    await page.goto('http://localhost:8080/t/'+tenant.id+'/mall/product/spu')
    await page.getByText('A企业办公礼盒（演示）',{exact:true}).first().waitFor({timeout:20000})
    check('A company sees its own product',!await page.getByText('平台办公礼盒（演示）',{exact:true}).count())
   }
   if(tenant.code==='report'){
    await page.goto('http://localhost:8080/t/'+tenant.id+'/report/go-view')
    await page.locator('iframe').waitFor({timeout:15000})
    const frame=page.frameLocator('iframe')
    await frame.getByText('C企业独立数据大屏（演示）',{exact:true}).first().waitFor({timeout:30000})
    check('C company embedded designer lists its own saved screen',!await frame.getByText('平台经营数据大屏（演示）',{exact:true}).count())
    check('designer URL never contains credentials',!(await page.locator('iframe').getAttribute('src')).includes('Token'))
    const allText=await frame.locator('body').innerText();console.log('DESIGNER',allText.slice(-800))
    const project=JSON.parse(fs.readFileSync('.runtime/report-demo.json')).find(p=>p.name.startsWith('C企业'))
    await page.locator('iframe').evaluate((el,id)=>{el.contentWindow.location.hash='/chart/home/'+id},project.id)
    await frame.getByText('C企业独立数据大屏（演示）',{exact:true}).first().waitFor({timeout:20000})
    await page.waitForTimeout(2000)
    await page.screenshot({path:'.runtime/module-report-editor.png',fullPage:true,animations:'disabled'})
    check('C company screen opens in editable canvas',await frame.locator('canvas').count()>0)
   }
  }
  for(let i=0;i<pages.length;i++){
   await pages[i].goto('http://localhost:8080/t/'+tenants[i].id+'/index')
   await pages[i].getByText('已开通能力',{exact:true}).waitFor({timeout:20000})
   check(tenants[i].code+' login survives other tenants in same browser')
  }
  check('no browser exceptions',errors.length===0)
  fs.writeFileSync('.runtime/module-tenants-ui.json',JSON.stringify({checks,errors},null,2))
 }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)})
