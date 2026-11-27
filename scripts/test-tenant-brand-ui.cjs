const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('fs')
const assert = require('assert/strict')

;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const entries = JSON.parse(fs.readFileSync('.runtime/tenant-demo.json')).tenants
  const admin = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin
  const checks = [], errors = []
  const check = (name, ok = true) => { assert.ok(ok, name); checks.push(name); console.log('PASS', name) }
  const observe = page => { page.on('pageerror', e => errors.push(e.message)); return page }
  async function pcLogin(page, entry) {
    await page.goto('http://localhost:8080/login?tenantName=' + encodeURIComponent(entry.name))
    await page.locator('.brand-heading strong').filter({ hasText: entry.platform }).waitFor({ timeout: 20000 })
    check(entry.slug + ' branded login and logo', await page.locator('.brand-heading img').getAttribute('src') === entry.logo)
    check(entry.slug + ' browser favicon', (await page.locator('link[rel=icon]').getAttribute('href')) === entry.logo)
    await page.locator('.login-form input').nth(1).fill(entry.username)
    await page.locator('input[type=password]:visible').fill(entry.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 35000 })
    check(entry.slug + ' brand retained after login', (await page.title()).includes(entry.platform))
  }
  let original, token
  async function adminApi(path, body, method) {
    const response = await fetch('http://localhost:8080/admin-api' + path, { method: method || (body ? 'POST' : 'GET'), headers: { 'Content-Type': 'application/json', 'tenant-id': '1', ...(token ? { Authorization: 'Bearer ' + token } : {}) }, body: body ? JSON.stringify(body) : undefined })
    const result = await response.json(); assert.equal(result.code, 0, result.msg); return result.data
  }
  try {
    token = (await adminApi('/system/auth/login', { username: admin.username, password: admin.password })).accessToken
    original = await adminApi('/work/brand/tenant/' + entries[0].id)
    for (const entry of entries) {
      const current = await adminApi('/work/brand/tenant/' + entry.id)
      entry.platform = current.name
      entry.logo = current.logoUrl
    }
    for (const entry of entries) {
      const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
      const page = observe(await context.newPage())
      await pcLogin(page, entry)
      await page.goto('http://localhost:8080/t/' + entry.id + '/crm/customer')
      await page.getByText(entry.customers[0], { exact: true }).first().waitFor({ timeout: 20000 })
      check(entry.slug + ' customer page is tenant scoped', !(await page.locator('body').innerText()).includes(entries.find(x => x.id !== entry.id).customers[0]))
      await page.screenshot({ path: '.runtime/tenant-' + entry.slug + '-customer.png', fullPage: true })
      await page.goto('http://localhost:8080/t/' + entry.id + '/system/work-brand')
      await page.getByText('租户独立品牌', { exact: true }).waitFor({ timeout: 20000 })
      await page.waitForFunction(name => document.querySelector('.brand-form input')?.value === name, entry.platform)
      check(entry.slug + ' own brand editor', await page.locator('.scope-actions .el-select').count() === 0)
      if (entry.slug === entries[0].slug) {
        await page.locator('.brand-form input').first().fill(entry.platform + '页面验证')
        await page.getByRole('button', { name: '保存租户品牌', exact: true }).click()
        await page.getByText('该租户品牌已更新', { exact: true }).waitFor()
        await page.waitForFunction(name => document.title.includes(name), entry.platform + '页面验证')
        check('tenant admin saved through actual brand form')
        const latest = await adminApi('/work/brand/tenant/' + entry.id)
        await adminApi('/work/brand/tenant/' + entry.id, { ...original, revision: latest.revision }, 'PUT')
      }
      await context.close()
    }
    const page = observe(await browser.newPage({ viewport: { width: 1440, height: 1000 } }))
    await page.goto('http://localhost:8080/login')
    await page.locator('input[type=password]:visible').fill(admin.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 35000 })
    await page.goto('http://localhost:8080/infra/config')
    await page.getByText('EAM 资产转移业务编号', { exact: true }).waitFor({ timeout: 20000 })
    check('configuration page Chinese renders correctly', !(await page.locator('body').innerText()).match(/èµ|å¤|ç¼|�/))
    await page.screenshot({ path: '.runtime/config-encoding-fixed.png', fullPage: true })
    await page.goto('http://localhost:8080/system/tenant/list')
    const row = page.locator('tr').filter({ hasText: entries[1].name })
    await row.getByRole('button', { name: '品牌设置', exact: true }).click()
    await page.waitForFunction(name => document.querySelector('.brand-form input')?.value === name, entries[1].platform)
    check('tenant list opens the selected tenant brand')
    await page.screenshot({ path: '.runtime/tenant-brand-editor.png', fullPage: true })
    await page.goto('http://localhost:8080/')
    const visit = page.locator('.el-select').filter({ hasText: '请选择租户' }).first()
    await visit.click()
    await page.getByRole('option', { name: entries[0].name, exact: true }).click()
    await page.waitForFunction(name => document.title.includes(name), entries[0].platform, { timeout: 15000 })
    check('platform tenant switch updates actual page brand')
    await page.screenshot({ path: '.runtime/platform-tenant-switch.png', fullPage: true })
    await page.locator('.el-select').filter({ hasText: entries[0].name }).first().click()
    await page.getByRole('option', { name: 'Work演示企业', exact: true }).click()
    await page.waitForFunction(() => document.title.includes('Work工作台'), null, { timeout: 15000 })
    check('switch back restores default brand')
    await page.close()

    const entry = entries[1]
    const mobile = observe(await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }))
    await mobile.goto('http://localhost:8081/?tenantName=' + encodeURIComponent(entry.name))
    await mobile.locator('.login-name').filter({ hasText: entry.platform }).waitFor({ timeout: 20000 })
    check('H5 login uses tenant brand')
    await mobile.locator('.login-card input').nth(1).fill(entry.username)
    await mobile.locator('.login-card input[type=password]').fill(entry.password)
    await mobile.locator('.login-card uni-button').click()
    await mobile.locator('.topbar .brand').filter({ hasText: entry.platform }).waitFor({ timeout: 25000 })
    check('H5 logged in brand stays tenant scoped')
    await mobile.locator('.bottom-nav uni-button').filter({ hasText: '客户' }).click()
    await mobile.getByText(entry.customers[0], { exact: true }).waitFor({ timeout: 15000 })
    check('H5 customer data uses tenant scope')
    await mobile.screenshot({ path: '.runtime/tenant-h5.png', fullPage: true })
    check('no horizontal overflow on H5', await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2))
    check('no browser errors', errors.length === 0)
    fs.writeFileSync('.runtime/tenant-brand-ui.json', JSON.stringify({ checks, errors }, null, 2))
  } finally {
    if (original) {
      const latest = await adminApi('/work/brand/tenant/' + entries[0].id)
      if (latest.name !== original.name) await adminApi('/work/brand/tenant/' + entries[0].id, { ...original, revision: latest.revision }, 'PUT')
    }
    await browser.close()
  }
})().catch(e => { console.error(e.stack); process.exit(1) })
