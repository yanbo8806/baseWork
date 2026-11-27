const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict'), crypto = require('node:crypto')
const base = process.env.SCREEN_BASE || 'http://localhost:8080'
const output = '.runtime/telecom-screen/qa'
;(async () => {
  const browser = await chromium.launch({ channel:'msedge', headless:true })
  const context = await browser.newContext({viewport:{width:1672,height:941},deviceScaleFactor:1})
  const page=await context.newPage(), checks=[], errors=[], forbidden=[]
  const record=(name,condition=true)=>{assert.ok(condition,name);checks.push(name);console.log('PASS',name)}
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',r=>{if(/\/admin-api\/(?:work\/dashboard|work\/native-iot|iot\/|crm\/|erp\/|bpm\/)/.test(r.url()))forbidden.push(new URL(r.url()).pathname)})
  const saved=JSON.parse(fs.readFileSync('.runtime/telecom-screen/instance.json','utf8'))
  const temporary=JSON.parse(fs.readFileSync('.runtime/telecom-screen/test-instance.json','utf8'))
  const ready=async()=>{await page.getByTestId('kpi-olt').waitFor();await page.waitForFunction(()=>document.querySelector('.source-badge')?.textContent.includes('独立演示实例'))}
  try {
    const account=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json','utf8')).admin
    await page.goto(base+'/t/1/login',{timeout:60000})
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button',{name:'登录',exact:true}).click()
    await page.waitForURL(u=>!u.pathname.endsWith('/login'),{timeout:60000})
    forbidden.length=0
    await page.goto(base+'/t/1/report/telecom-screen?instance='+saved.id,{timeout:60000});await ready()
    record('Saved independent instance loads the reference telecom metrics',(await page.getByTestId('kpi-olt').innerText()).includes('1,362'))
    record('Charts are rendered from data, not reference screenshots',await page.locator('canvas').count()===2)
    await page.emulateMedia({reducedMotion:'no-preference'})
    await page.waitForFunction(()=>!document.querySelector('.telecom-viewport')?.classList.contains('motion-paused'))
    const flowBefore=await page.locator('.flow-line').first().evaluate(el=>getComputedStyle(el).strokeDashoffset)
    await page.waitForFunction(value=>getComputedStyle(document.querySelector('.flow-line')).strokeDashoffset!==value,flowBefore,{timeout:5000})
    record('Live flight-line animation actually advances between frames')
    await page.getByRole('button',{name:'查看长武区域',exact:true}).click()
    record('Map node selection is interactive',(await page.locator('.screen-toast').innerText()).includes('长武'))
    await page.locator('.screen-toast').getByRole('button',{name:'关闭',exact:true}).click()
    const frame=page.locator('.map-scene>g').first();const previous=await frame.getAttribute('transform')
    await page.getByRole('button',{name:'放大业务地图',exact:true}).click({force:true})
    record('Map zoom updates the actual scene transform',await frame.getAttribute('transform')!==previous)
    await page.getByRole('button',{name:'复位业务地图',exact:true}).click({force:true})
    await page.locator('.screen-toolbar').getByRole('button',{name:'暂停动效',exact:true}).click({force:true})
    record('Animation pause stops the decorative animation state',await page.locator('.telecom-viewport').evaluate(el=>el.classList.contains('motion-paused')))
    await page.locator('.screen-toolbar').getByRole('button',{name:'开启动效',exact:true}).click({force:true})
    await page.getByRole('button',{name:'动效设置',exact:true}).click({force:true})
    await page.getByRole('button',{name:'保存本屏动效',exact:true}).click()
    record('Effects persist under tenant, owner and instance key',await page.evaluate(id=>Object.keys(localStorage).some(k=>k.startsWith('work.screen.effects.1.')&&k.endsWith(id)),saved.id))
    await page.getByRole('button',{name:'关闭配置',exact:true}).click()
    for(const [width,height] of [[1366,768],[1920,1080],[1672,941]]){
      await page.setViewportSize({width,height});await page.waitForTimeout(200)
      const fits=await page.locator('.telecom-stage').evaluate(el=>{const b=el.getBoundingClientRect();return b.left>=-1&&b.top>=-1&&b.right<=innerWidth+1&&b.bottom<=innerHeight+1})
      record(width+'x'+height+' contains the complete fixed stage',fits)
    }
    await page.emulateMedia({reducedMotion:'reduce'});await page.waitForFunction(()=>document.querySelector('.telecom-viewport')?.classList.contains('motion-paused'),{},{timeout:5000})
    record('Reduced motion preference disables active animation',await page.locator('.telecom-viewport').evaluate(el=>el.classList.contains('motion-paused')))
    await page.emulateMedia({reducedMotion:'no-preference'})
    await page.goto(base+'/t/1/report/telecom-screen?instance='+temporary.id);await ready()
    await page.getByRole('button',{name:'数据配置',exact:true}).click({force:true})
    const editor=page.getByRole('textbox',{name:'独立大屏 JSON 数据',exact:true})
    const payload=JSON.parse(await editor.inputValue());payload.metrics.oltDevices=88;payload.qualityTrend[0].value=1234
    await editor.fill(JSON.stringify(payload,null,2));await page.getByRole('button',{name:'应用预览',exact:true}).click()
    record('Changing one independent metric updates real KPI UI',(await page.getByTestId('kpi-olt').innerText()).includes('88'))
    const save=page.waitForResponse(r=>r.request().method()==='PUT'&&r.url().includes('/work/screen-instances/'))
    await page.getByRole('button',{name:'保存当前实例',exact:true}).click();assert.equal((await (await save).json()).code,0)
    await page.reload();await ready();record('Saved data survives full reload',(await page.getByTestId('kpi-olt').innerText()).includes('88'))
    await page.getByRole('button',{name:'数据配置',exact:true}).click({force:true})
    const staleDraft=await page.getByRole('textbox',{name:'独立大屏 JSON 数据',exact:true}).inputValue()
    const credentials=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json','utf8')).admin
    const login=await context.request.post(base+'/admin-api/system/auth/login',{headers:{'tenant-id':'1'},data:{username:credentials.username,password:credentials.password}})
    const token=(await login.json()).data.accessToken
    const headers={'tenant-id':'1',Authorization:'Bearer '+token}
    const fresh=(await (await context.request.get(base+'/admin-api/work/screen-instances/'+temporary.id,{headers})).json()).data
    fresh.payload.metrics.oltDevices=99
    const external=await context.request.put(base+'/admin-api/work/screen-instances/'+temporary.id,{headers,data:{name:fresh.name,dataKind:fresh.dataKind,revision:fresh.revision,payload:fresh.payload}})
    assert.equal((await external.json()).code,0)
    await page.getByRole('textbox',{name:'独立大屏 JSON 数据',exact:true}).fill(staleDraft)
    const conflict=page.waitForResponse(r=>r.request().method()==='PUT'&&r.url().includes('/work/screen-instances/'))
    await page.getByRole('button',{name:'保存当前实例',exact:true}).click()
    record('Old editor draft cannot overwrite a concurrent update',(await (await conflict).json()).code===409)
    await page.reload();await ready();record('Concurrent data remains intact after rejected save',(await page.getByTestId('kpi-olt').innerText()).includes('99'))
    await page.route('**/admin-api/work/screen-instances/'+temporary.id,route=>route.fulfill({json:{code:404,msg:'测试无访问权限'}}))
    await page.reload();await page.getByTestId('kpi-olt').waitFor();await page.waitForFunction(()=>document.querySelector('.source-badge')?.textContent.includes('异常'))
    record('Denied instance never displays previous customer or demo numbers',(await page.getByTestId('kpi-olt').innerText()).includes('--')&&!(await page.getByTestId('kpi-olt').innerText()).includes('1,362'))
    await page.unroute('**/admin-api/work/screen-instances/'+temporary.id)
    await page.goto(base+'/t/1/report/telecom-screen?instance='+saved.id);await ready()
    await page.evaluate(async()=>{await document.fonts.ready;await Promise.all(Array.from(document.images).map(i=>i.decode().catch(()=>{})));await window.__img2codeFreeze()})
    await page.screenshot({path:output+'/final.png',animations:'disabled'})
    await page.screenshot({path:output+'/final-repeat.png',animations:'disabled'})
    await page.getByTestId('kpi-olt').screenshot({path:output+'/olt-final.png',animations:'disabled'})
    const a=crypto.createHash('sha256').update(fs.readFileSync(output+'/final.png')).digest('hex'),b=crypto.createHash('sha256').update(fs.readFileSync(output+'/final-repeat.png')).digest('hex')
    record('Repeated frozen screenshot is byte-identical',a===b)
    record('Screen makes no platform business-data requests',forbidden.length===0)
    record('No browser exceptions',errors.length===0)
    fs.writeFileSync('.runtime/telecom-screen/ui-verification.json',JSON.stringify({checks,errors,forbidden,source:base,instanceId:saved.id,screenshot:output+'/final.png',deterministic:a===b,hash:a},null,2))
  } catch(e){await page.screenshot({path:output+'/ui-error.png'}).catch(()=>{});console.error(JSON.stringify({errors,forbidden,url:page.url()}));throw e}
  finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1})
