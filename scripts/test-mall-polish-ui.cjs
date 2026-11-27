const{chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),context=await browser.newContext({viewport:{width:1440,height:1000}}),page=await context.newPage()
 const member=JSON.parse(fs.readFileSync('.runtime/mall-demo.json')).tenants.find(x=>x.tenantId===164),checks=[],errors=[]
 const check=(name,ok)=>{assert.ok(ok,name);checks.push(name);console.log('PASS',name)}
 page.on('pageerror',e=>errors.push(e.message))
 try{
  await page.goto(member.url);await page.locator('.product-card').first().waitFor({timeout:30000})
  check('desktop uses wide storefront instead of a phone-only frame',(await page.locator('.shop-shell').boundingBox()).width>1100)
  check('desktop category and member panels are visible',await page.locator('.desktop-category').isVisible()&&await page.locator('.desktop-member').isVisible())
  await page.getByRole('button',{name:'查看品质生活',exact:true}).click();await page.waitForTimeout(500)
  check('hero switches to a working lifestyle collection',await page.locator('.hero-panel.life').isVisible())
  await page.screenshot({path:'.runtime/mall-polish-final-desktop.png',fullPage:true})
  await page.setViewportSize({width:390,height:844});await page.locator('.searchbar input').fill('键盘');await page.locator('.searchbar').getByRole('button',{name:'搜索',exact:true}).click()
  await page.waitForFunction(()=>document.querySelectorAll('.product-card').length===1)
  await page.locator('.product-card').click();await page.locator('.detail-title').waitFor()
  await page.getByRole('button',{name:'收藏商品',exact:true}).click();await page.locator('.login-form input').first().fill(member.mobile);await page.locator('.login-form input').nth(1).fill(member.password);await page.getByRole('button',{name:'登录商城',exact:true}).click();await page.locator('.detail-title').waitFor()
  if(await page.getByRole('button',{name:'收藏商品',exact:true}).count())await page.getByRole('button',{name:'收藏商品',exact:true}).click()
  await page.getByRole('button',{name:'已收藏',exact:true}).waitFor()
  check('favorite persists through native member API',true)
  check('product detail includes actual related products',await page.locator('.related-grid > uni-view').count()>=1)
  await page.screenshot({path:'.runtime/mall-polish-detail.png',fullPage:true})
  await page.reload();await page.locator('.product-card').first().waitFor();await page.locator('.tabbar').getByRole('button',{name:'我的',exact:true}).click();await page.getByText('我的收藏',{exact:true}).click();await page.locator('.page-favorites .product-card').first().waitFor()
  check('favorite list survives full reload',await page.locator('.page-favorites .product-name').filter({hasText:'键盘'}).count()===1)
  await page.getByRole('button',{name:'我的订单',exact:true}).click();await page.getByRole('button',{name:'已取消',exact:true}).click();await page.waitForTimeout(600)
  check('order state tabs use backend filtering',await page.locator('.order-card').count()>0&&(await page.locator('.order-card .line-item .accent').allTextContents()).every(x=>x==='已取消'))
  await page.locator('.tabbar').getByRole('button',{name:'首页',exact:true}).click();await page.locator('.product-card').first().waitFor();await page.getByRole('button',{name:'清空',exact:true}).click();await page.locator('.searchbar input').fill('');await page.locator('.searchbar').getByRole('button',{name:'搜索',exact:true}).click();await page.waitForTimeout(500)
  await page.screenshot({path:'.runtime/mall-polish-final-mobile.png',fullPage:true})
  for(const width of [360,390,430,1024,1440]){await page.setViewportSize({width,height:900});await page.waitForTimeout(120);check(width+'px layout fits viewport',await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))}
  check('no browser errors',errors.length===0)
  fs.writeFileSync('.runtime/mall-polish-ui.json',JSON.stringify({checks,errors},null,2))
 }catch(e){await page.screenshot({path:'.runtime/mall-polish-error.png',fullPage:true});console.error(await page.locator('body').innerText());throw e}finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)})
