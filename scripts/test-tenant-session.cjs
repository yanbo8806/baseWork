const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('fs')
const assert = require('assert/strict')

;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
  // LAN HTTP does not expose crypto.randomUUID; the cache generation marker must still work.
  await context.addInitScript(() => { Object.defineProperty(crypto, 'randomUUID', { value: undefined, configurable: true }) })
  const adminAccount = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin
  const tenants = JSON.parse(fs.readFileSync('.runtime/tenant-demo.json')).tenants
  const admin = { id: 1, name: 'Work演示企业', platform: 'Work工作台', username: adminAccount.username, password: adminAccount.password }
  const checks = [], errors = [], pages = []
  const check = (name, ok = true) => { assert.ok(ok, name); checks.push(name); console.log('PASS', name) }
  const newPage = async (entry, mobile = false) => {
    const page = await context.newPage()
    if (mobile) await page.setViewportSize({ width: 390, height: 844 })
    page.on('pageerror', e => errors.push(e.message))
    const seen = []
    page.on('request', request => {
      if (request.url().includes('/admin-api/') && request.headers().authorization) {
        seen.push({ path: new URL(request.url()).pathname, tenantId: request.headers()['tenant-id'] })
      }
    })
    pages.push({ page, seen, entry, mobile })
    return page
  }
  async function api(path, headers, body) {
    const response = await fetch('http://localhost:8080/admin-api' + path, {
      headers: { 'Content-Type': 'application/json', ...headers },
      method: body ? 'POST' : 'GET', body: body ? JSON.stringify(body) : undefined
    })
    const result = await response.json(); assert.equal(result.code, 0, result.msg); return result.data
  }
  async function login(page, entry, legacy = false) {
    await page.goto('http://localhost:8080/' + (legacy ? 'login?tenantName=' + encodeURIComponent(entry.name) : 't/' + entry.id + '/login'))
    await page.locator('.brand-heading strong').filter({ hasText: entry.platform }).waitFor({ timeout: 30000 })
    check(entry.name + ' opens correct login without borrowing another account', new URL(page.url()).pathname === '/t/' + entry.id + '/login')
    await page.locator('.login-form input').nth(1).fill(entry.username)
    await page.locator('input[type=password]:visible').fill(entry.password)
    if (entry.id === tenants[0].id && !await page.locator('.el-checkbox').evaluate(el=>el.classList.contains('is-checked'))) await page.locator('.el-checkbox').click()
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 30000 })
    check(entry.name + ' retains its branded tenant URL after login', page.url().includes('/t/' + entry.id + '/') && (await page.title()).includes(entry.platform))
  }
  async function customerPage(page, entry) {
    await page.goto('http://localhost:8080/t/' + entry.id + '/crm/customer')
    await page.getByText(entry.customers[0], { exact: true }).first().waitFor({ timeout: 20000 })
    const body = await page.locator('body').innerText()
    check(entry.name + ' sees own customer list', tenants.filter(x => x.id !== entry.id).every(x => !body.includes(x.customers[0])))
  }
  async function logout(page) {
    await page.locator('.el-dropdown').filter({ has: page.locator('.el-avatar') }).click()
    await page.getByText('退出系统', { exact: true }).click()
    await page.getByRole('button', { name: '确定', exact: true }).click()
    await page.locator('input[type=password]:visible').waitFor({ timeout: 20000 })
  }
  try {
    // Brand settings may have been edited by the user after demo creation; never reset them for tests.
    for (const entry of [admin, ...tenants]) {
      const brand = await api('/work/brand/public?tenantId=' + entry.id, {})
      entry.platform = brand.name
      entry.logo = brand.logoUrl
    }
    // Reproduce the existing installation: an unscoped administrator token already exists.
    const old = await api('/system/auth/login', { 'tenant-id': '1' }, { username: admin.username, password: admin.password })
    const pAdmin = await newPage(admin)
    await pAdmin.goto('http://localhost:8080/login')
    await pAdmin.locator('.login-form:visible').waitFor({ timeout: 30000 })
    await pAdmin.evaluate(token => {
      const encode = value => JSON.stringify({ c: Date.now(), e: Date.now() + 86400000, v: JSON.stringify(value) })
      localStorage.removeItem('work:v2:pc:tenant:1:legacy-import-checked')
      localStorage.setItem('tenantId', encode(1))
      localStorage.setItem('ACCESS_TOKEN', encode(token.accessToken))
      localStorage.setItem('REFRESH_TOKEN', encode(token.refreshToken))
    }, old)
    await pAdmin.reload()
    await pAdmin.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 30000 })
    check('existing administrator session imported only to tenant 1', pAdmin.url().includes('/t/1/'))

    const pQinghe = await newPage(tenants[1])
    await login(pQinghe, tenants[1], true)
    check('Qinghe does not inherit remembered account from another enterprise', await pQinghe.evaluate(id => localStorage.getItem('work:v2:pc:tenant:'+id+':loginForm') === null, tenants[1].id))
    const pXinghe = await newPage(tenants[0])
    await login(pXinghe, tenants[0], true)
    check('three logins coexist in one browser context', context.pages().length === 3)
    await customerPage(pQinghe, tenants[1])
    await customerPage(pXinghe, tenants[0])
    await pAdmin.reload()
    await pAdmin.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 30000 })
    check('other tenant logins do not change administrator permissions', (await pAdmin.locator('body').innerText()).includes('平台管理'))
    const pVisit = await newPage(admin)
    await pVisit.goto('http://localhost:8080/t/1/')
    await pVisit.getByText('已审核订单金额', { exact: true }).waitFor()
    await pVisit.locator('.el-select').filter({hasText:'请选择租户'}).first().click()
    await pVisit.getByRole('option',{name:tenants[0].name,exact:true}).click()
    await pVisit.waitForFunction(name=>document.title.includes(name),tenants[0].platform)
    await pAdmin.reload()
    await pAdmin.getByText('已审核订单金额', { exact: true }).waitFor()
    check('platform tenant-visit selection is local to its tab', (await pAdmin.title()).includes(admin.platform))
    await pVisit.close()
    await pQinghe.reload()
    await pQinghe.getByText(tenants[1].customers[0], { exact: true }).first().waitFor()
    await pQinghe.screenshot({ path: '.runtime/tenant-session-qinghe.png', fullPage: true })

    // Account switch within one tenant must invalidate stale in-memory user/role state in its other tabs.
    const pSibling = await newPage(tenants[0])
    await pSibling.goto('http://localhost:8080/t/'+tenants[0].id+'/')
    await pSibling.getByText('已审核订单金额',{exact:true}).waitFor()
    await logout(pSibling)
    await pXinghe.locator('input[type=password]:visible').waitFor({timeout:20000})
    check('logout invalidates sibling tabs of the same tenant only')
    await pSibling.close()
    await login(pXinghe,tenants[0])
    await customerPage(pXinghe,tenants[0])

    // Force access-token renewal on a second tab of the same tenant while the other logins are live.
    const pRefresh = await newPage(tenants[1])
    await pRefresh.goto('http://localhost:8080/t/' + tenants[1].id + '/crm/customer')
    await pRefresh.getByText(tenants[1].customers[0], { exact: true }).first().waitFor()
    let injected = false
    await pRefresh.route('**/admin-api/crm/customer/page**', async route => {
      if (!injected) { injected = true; await route.fulfill({ contentType: 'application/json', body: JSON.stringify({ code: 401, msg: 'test access-token expiration' }) }) }
      else await route.continue()
    })
    const refresh = pRefresh.waitForRequest(r => r.url().includes('/system/auth/refresh-token'))
    await pRefresh.getByRole('button', { name: '搜索', exact: true }).click()
    const request = await refresh
    check('refresh token is sent under correct tenant', request.headers()['tenant-id'] === String(tenants[1].id))
    await pRefresh.getByText(tenants[1].customers[0], { exact: true }).first().waitFor()
    await pRefresh.close()

    await logout(pQinghe)
    check('tenant logout stays on its own entry', pQinghe.url().includes('/t/' + tenants[1].id + '/login'))
    await pXinghe.reload()
    await pXinghe.getByText(tenants[0].customers[0], { exact: true }).first().waitFor()
    await pAdmin.reload()
    await pAdmin.getByText('已审核订单金额', { exact: true }).waitFor()
    check('logging out Qinghe leaves Xinghe and platform signed in')

    await pAdmin.goto('http://localhost:8080/t/1/system/tenant/list')
    await pAdmin.getByRole('button',{name:'品牌设置',exact:true}).first().waitFor()
    await context.grantPermissions(['clipboard-read','clipboard-write'],{origin:'http://localhost:8080'})
    await pAdmin.locator('tr').filter({hasText:tenants[1].name}).getByRole('button',{name:'登录链接',exact:true}).click()
    check('tenant list copies stable ID entry rather than a company-name query', await pAdmin.evaluate(()=>navigator.clipboard.readText()) === 'http://localhost:8080/t/'+tenants[1].id+'/login')

    // Same-tab navigation also must not fall back to its previous administrator session.
    await pAdmin.goto('http://localhost:8080/login?tenantName=' + encodeURIComponent(tenants[1].name))
    await pAdmin.locator('.brand-heading strong').filter({ hasText: tenants[1].platform }).waitFor()
    check('pasting named tenant link in administrator tab shows that tenant login', pAdmin.url().includes('/t/' + tenants[1].id + '/login'))
    await pAdmin.goto('http://localhost:8080/t/1/')
    await pAdmin.getByText('已审核订单金额', { exact: true }).waitFor()
    check('returning to platform entry restores its own session')

    const pDomain=await newPage(tenants[1])
    await pDomain.route('**/system/tenant/get-by-website?*',route=>route.fulfill({contentType:'application/json',body:JSON.stringify({code:0,data:{id:tenants[1].id,name:tenants[1].name}})}))
    await pDomain.goto('http://localhost:8080/login')
    await pDomain.locator('.brand-heading strong').filter({hasText:tenants[1].platform}).waitFor()
    check('domain mapping uses the same isolated entry resolver',pDomain.url().includes('/t/'+tenants[1].id+'/login'))
    await pDomain.close()

    const pSelect=await newPage({id:0,name:'entry selection'})
    await pSelect.goto('http://localhost:8080/t/'+tenants[1].id+'/login')
    await pSelect.locator('.login-form:visible input').first().fill(tenants[0].name)
    await pSelect.getByRole('button',{name:'进入此企业',exact:true}).click()
    await pSelect.getByText('已审核订单金额',{exact:true}).waitFor()
    check('enterprise name selector changes entry without reusing prior tenant tokens',pSelect.url().includes('/t/'+tenants[0].id+'/'))
    await pSelect.close()

    const bad = await newPage({ id: 0, name: 'invalid' })
    await bad.goto('http://localhost:8080/t/999999999999/login')
    await bad.getByText('无法打开企业工作台', { exact: true }).waitFor()
    check('unknown tenant fails closed instead of opening Work')
    await bad.goto('http://localhost:8080/login?tenantName=' + encodeURIComponent('不存在的企业测试'))
    await bad.getByText('无法打开企业工作台', { exact: true }).waitFor()
    check('unknown enterprise name never borrows an existing login')
    await bad.close()

    const mobilePages = []
    for (const entry of [admin, tenants[1], tenants[0]]) {
      const page = await newPage(entry, true)
      await page.goto('http://localhost:8081/?tenantName=' + encodeURIComponent(entry.name))
      await page.locator('.login-name').filter({ hasText: entry.platform }).waitFor({ timeout: 30000 })
      await page.locator('.login-card input').nth(1).fill(entry.username)
      await page.locator('.login-card input[type=password]').fill(entry.password)
      await page.locator('.login-card uni-button.primary').click()
      await page.locator('.topbar .brand').filter({ hasText: entry.platform }).waitFor({ timeout: 25000 })
      check('H5 ' + entry.name + ' has independent tenant session', page.url().includes('/t/' + entry.id + '/'))
      mobilePages.push(page)
    }
    for (const index of [1, 2]) {
      const page = mobilePages[index], entry = index === 1 ? tenants[1] : tenants[0]
      await page.locator('.bottom-nav uni-button').filter({ hasText: '客户' }).click()
      await page.getByText(entry.customers[0], { exact: true }).waitFor()
      check('H5 '+entry.name+' data stays isolated')
    }
    await mobilePages[1].locator('.topbar uni-button').click()
    await mobilePages[1].locator('.login-card').waitFor()
    await mobilePages[0].reload()
    await mobilePages[0].locator('.topbar .brand').filter({ hasText: admin.platform }).waitFor()
    await mobilePages[2].reload()
    await mobilePages[2].locator('.topbar .brand').filter({ hasText: tenants[0].platform }).waitFor()
    check('H5 tenant logout leaves the other two mobile accounts signed in')

    for (const item of pages.filter(x => x.entry.id > 0 && x.page !== pAdmin)) {
      check('all authenticated requests use expected tenant '+item.entry.name+(item.mobile?' H5':''), item.seen.every(r => r.tenantId === String(item.entry.id)))
    }
    check('no browser exceptions', errors.length === 0)
    fs.writeFileSync('.runtime/tenant-session-verification.json', JSON.stringify({ checks, errors, sameBrowserContext: true }, null, 2))
  } finally { await browser.close() }
})().catch(error => { console.error(error.stack); process.exit(1) })
