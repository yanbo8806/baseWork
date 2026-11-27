const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs')
;(async () => {
  const browser = await chromium.launch({ channel:'msedge', headless:true })
  const context = await browser.newContext({viewport:{width:1460,height:1000}})
  const page=await context.newPage(),errors=[],results=[]
  let route='login'
  page.on('pageerror',e=>errors.push({route,error:e.message}))
  page.on('response',async r=>{if(r.url().includes('/admin-api/')){const from=route;try{const d=await r.json();if(d.code)errors.push({route:from,path:new URL(r.url()).pathname,code:d.code,message:d.msg})}catch{}}})
  try{
    await page.goto('http://localhost:8080/t/1/login')
    await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
    await page.getByRole('button',{name:'登录',exact:true}).click()
    await page.getByText('已开通能力',{exact:true}).waitFor({timeout:40000})
    const ids=[8201,8215,8216,12801,8304,8351,8390,8040,1478,1610,1534,1896,1944,1902,1988,1417,1350,1384,1347,967,1098,220,471,518,270,118,142,273,1419,1425,911,816,825,341]
    const pages=JSON.parse(fs.readFileSync('.runtime/expanded-page-list.json')).filter(p=>ids.includes(p.id)&&p.visible)
    pages.unshift({id:933000,name:'基座能力',path:'/system/capabilities'})
    for(const p of pages){
      route=p.path;const start=errors.length
      try{
        await page.goto('http://localhost:8080/t/1'+route,{timeout:25000,waitUntil:'domcontentloaded'})
        await page.waitForTimeout(route==='/report/go-view'?7000:1500)
        const text=await page.locator('body').innerText()
        const frames=[]
        for(const frame of page.frames().slice(1))frames.push({url:frame.url().split('?')[0],text:(await frame.locator('body').innerText({timeout:2000}).catch(()=>'' )).slice(-900)})
        results.push({name:p.name,path:route,missing:text.includes('抱歉，您访问的页面不存在'),errors:errors.slice(start),frames})
        console.log(JSON.stringify(results.at(-1)))
      }catch(e){results.push({name:p.name,path:route,error:e.message.slice(0,220)});console.log('ERROR',route,e.message.slice(0,180))}
      fs.writeFileSync('.runtime/expanded-page-audit.json',JSON.stringify({results,errors},null,2))
    }
    route='/system/tenant/package'
    await page.goto('http://localhost:8080/t/1'+route)
    await page.getByRole('button',{name:'新增',exact:true}).click()
    await page.getByRole('button',{name:'A 企业 · 商城套餐',exact:true}).waitFor({timeout:15000})
    await page.getByRole('button',{name:'A 企业 · 商城套餐',exact:true}).click()
    await page.waitForTimeout(500)
    await page.screenshot({path:'.runtime/module-package-picker.png',fullPage:true,animations:'disabled'})
    console.log('Package module picker ready')
    fs.writeFileSync('.runtime/expanded-page-audit.json',JSON.stringify({results,errors},null,2))
  }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)})
