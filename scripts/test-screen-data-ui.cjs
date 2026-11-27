/** Browser roundtrip in an isolated QA instance; seeds and customer instances are never edited. */
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')
const target = process.env.SCREEN_QA_TARGET || 'standalone'
assert.ok(['standalone','saas'].includes(target))
const folder = '.runtime/screen-data'
const receipt = JSON.parse(fs.readFileSync(folder+'/'+target+'-demo.json','utf8'))
const stored = JSON.parse(fs.readFileSync(target === 'standalone' ? '.runtime/standalone/acceptance-account.json' : '.runtime/demo-accounts.json','utf8'))
const account = target === 'standalone' ? stored : stored.admin
const checks = [], errors = [], businessCalls = []
function check(label, ok=true) { assert.ok(ok, label); checks.push(label); console.log('PASS', label) }
;(async () => {
  const browser = await chromium.launch({channel:'msedge',headless:true})
  const context = await browser.newContext({viewport:{width:1672,height:941}})
  const page = await context.newPage()
  page.on('pageerror', error => errors.push(error.message))
  const login = await (await context.request.post(receipt.origin+'/admin-api/system/auth/login', {
    headers:{'tenant-id':String(receipt.tenantId)}, data:{username:account.username,password:account.password}
  })).json()
  assert.equal(login.code,0)
  async function api(endpoint,data,method='GET') {
    const result = await (await context.request.fetch(receipt.origin+'/admin-api'+endpoint, {
      method,headers:{'tenant-id':String(receipt.tenantId),Authorization:'Bearer '+login.data.accessToken},data
    })).json()
    return result
  }
  let createdId
  try {
    await page.goto(receipt.origin+(target==='standalone'?'':'/t/'+receipt.tenantId)+'/login',{timeout:60000})
    await page.locator('input[type=password]:visible').waitFor()
    await page.locator('input[placeholder*=用户名]:visible,input[placeholder*=账号]:visible').first().fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button',{name:'登录',exact:true}).click()
    await page.waitForURL(url=>!url.pathname.endsWith('/login'),{timeout:60000})
    await page.goto(receipt.managementUrl)
    await page.getByTestId('screen-management').waitFor()
    check('Screen data management is available from the normal module menu',await page.locator('.el-menu').getByText('独立客户大屏',{exact:true}).count()>0)
    await page.getByTestId('screen-instance-table').getByRole('row').filter({hasText:receipt.id}).waitFor()
    check('Seeded independent demo is listed')
    page.on('request', request => {
      const url = new URL(request.url()).pathname
      if (['/work/dashboard','/work/native-iot','/iot/','/crm/','/erp/','/bpm/'].some(prefix=>url.startsWith('/admin-api'+prefix))) businessCalls.push(url)
    })
    await page.goto(receipt.url)
    await page.waitForFunction(()=>document.querySelector('[data-testid=kpi-olt] .kpi-value strong')?.textContent==='1,362')
    check('Persisted demo drives the screen and is labeled as demonstration',(await page.locator('.source-badge').innerText()).includes('演示'))
    await page.screenshot({path:folder+'/'+target+'-demo-screen.png',fullPage:true})
    await page.goto(receipt.managementUrl)
    await page.getByRole('button',{name:'创建独立大屏',exact:true}).click()
    const dialog = page.getByRole('dialog').filter({hasText:'创建独立大屏'})
    await dialog.getByRole('textbox',{name:'实例名称',exact:true}).fill('QA 关系数据回写 '+Date.now())
    const metric = dialog.getByTestId('metric-oltDevices').locator('input')
    check('New customer dataset begins with unknown rather than borrowed data',await metric.inputValue()==='')
    await metric.fill('246')
    await dialog.getByRole('tab',{name:'趋势与分布',exact:true}).click()
    await dialog.getByRole('button',{name:'添加趋势项',exact:true}).click()
    await dialog.getByRole('textbox',{name:'趋势日期',exact:true}).fill('11.09')
    await dialog.getByRole('spinbutton',{name:'趋势数值',exact:true}).fill('18000')
    const creation = page.waitForResponse(response=>response.request().method()==='POST'&&new URL(response.url()).pathname==='/admin-api/work/screen-instances')
    await dialog.getByRole('button',{name:'保存独立数据',exact:true}).click()
    const created = await (await creation).json();assert.equal(created.code,0,created.msg);createdId=created.data.id
    await dialog.waitFor({state:'hidden'})
    const saved = (await api('/work/screen-instances/'+createdId)).data
    check('Browser form saves metrics, chart values and unknowns through the real API',saved.payload.metrics.oltDevices===246&&saved.payload.metrics.onlineRate===null&&saved.payload.qualityTrend[0].value===18000)
    await page.getByTestId('screen-instance-table').getByRole('row').filter({hasText:createdId}).getByRole('button',{name:'预览',exact:true}).click()
    await page.waitForFunction(()=>document.querySelector('[data-testid=kpi-olt] .kpi-value strong')?.textContent==='246')
    await page.reload()
    await page.waitForFunction(()=>document.querySelector('[data-testid=kpi-olt] .kpi-value strong')?.textContent==='246')
    check('Customer screen retains SQL data after a fresh reload and hides demo branding',await page.locator('.screen-brand').count()===0)
    const changed = structuredClone(saved.payload)
    changed.metrics.oltDevices=247
    changed.qualityTrend=[{date:'11.10',value:18200}]
    changed.issues=[];changed.vipCustomers=[]
    const updated = await api('/work/screen-instances/'+createdId,{name:saved.name,dataKind:saved.dataKind,payload:changed,revision:saved.revision},'PUT')
    check('Update advances revision and replaces child rows',updated.code===0&&updated.data.revision===saved.revision+1)
    const stale = await api('/work/screen-instances/'+createdId,{name:saved.name,dataKind:saved.dataKind,payload:saved.payload,revision:saved.revision},'PUT')
    check('Stale drafts cannot overwrite newer relational data',stale.code===409)
    await page.reload()
    await page.waitForFunction(()=>document.querySelector('[data-testid=kpi-olt] .kpi-value strong')?.textContent==='247')
    check('Updated data reaches the displayed KPI')
    check('A separate demo instance remains unchanged',(await api('/work/screen-instances/'+receipt.id)).data.payload.metrics.oltDevices===1362)
    check('Dashboard requests no platform business datasets',businessCalls.length===0)
    check('No browser exceptions',errors.length===0)
  } finally {
    if (createdId) {
      const current = (await api('/work/screen-instances/'+createdId)).data
      const archived = await api('/work/screen-instances/'+createdId+'/lifecycle',{lifecycle:'archived',revision:current.revision},'PUT')
      assert.equal(archived.code,0,'Could not archive own QA instance')
    }
    fs.writeFileSync(folder+'/'+target+'-ui-verification.json',JSON.stringify({checks,errors,businessCalls,qaInstanceId:createdId},null,2))
    await browser.close()
  }
})().catch(error=>{console.error(error.stack);process.exitCode=1})
