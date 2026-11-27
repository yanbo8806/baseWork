const fs = require('node:fs')
const assert = require('node:assert/strict')
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const root = '.runtime/pipe-erp', base = 'http://localhost:8190'
const account = JSON.parse(fs.readFileSync(root + '/instance/bootstrap-admin.json', 'utf8'))
const state = JSON.parse(fs.readFileSync(root + '/instance/installation.json', 'utf8'))
assert.equal(state.company, '管材ERP验收企业')
;(async () => {
  const login = await (await fetch(base + '/admin-api/system/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json', 'tenant-id': String(state.tenantId) }, body: JSON.stringify({ username: account.username, password: account.password }) })).json()
  assert.equal(login.code, 0)
  const permissions = await (await fetch(base + '/admin-api/system/auth/get-permission-info', { headers: { Authorization: 'Bearer ' + login.data.accessToken, 'tenant-id': String(state.tenantId) } })).json()
  assert.equal(permissions.code, 0)
  const pages = []
  function collect(nodes, parent = '') {
    for (const node of nodes) {
      const path = node.path.startsWith('/') ? node.path : parent + '/' + node.path
      if (node.component && !path.startsWith('/pipe/')) pages.push({ path, name: node.name })
      collect(node.children || [], path)
    }
  }
  collect(permissions.data.menus)
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
  await context.addInitScript(() => Object.defineProperty(globalThis.crypto, 'randomUUID', { configurable: true, value: undefined }))
  const page = await context.newPage(), results = []
  let current
  page.on('pageerror', error => current?.errors.push({ kind: 'javascript', message: error.message.slice(0, 200) }))
  page.on('response', async response => {
    if (!current || !response.url().includes('/admin-api/')) return
    const target = current
    try {
      const body = await response.json()
      if (body.code && body.code !== 200) target.errors.push({ kind: 'api', path: new URL(response.url()).pathname, code: body.code })
    } catch { if (response.status() >= 400) target.errors.push({ kind: 'http', path: new URL(response.url()).pathname, code: response.status() }) }
  })
  try {
    await page.goto(base + '/login')
    await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(url => !url.pathname.endsWith('/login'), { timeout: 90000 })
    for (const item of pages) {
      current = { ...item, errors: [] }
      results.push(current)
      await page.goto(base + item.path)
      await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {})
      await page.waitForTimeout(350)
      if (item.path === '/mes/dv/machinery' && !current.errors.length) {
        await page.getByRole('button', { name: '新增', exact: true }).click()
        const form = page.getByRole('dialog'); await form.waitFor()
        await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {})
        await form.getByRole('button', { name: /取.*消/ }).click()
        await form.waitFor({ state: 'hidden' })
        await page.locator('.el-table__row .el-link').first().click()
        await form.waitFor()
        for (const name of ['点检记录', '保养记录', '维修记录']) {
          await form.getByRole('tab', { name, exact: true }).click()
          await page.waitForLoadState('networkidle', { timeout: 15000 }).catch(() => {})
        }
        await form.getByRole('button', { name: /取.*消/ }).click()
        await form.waitFor({ state: 'hidden' })
      }
      if (await page.locator('body').innerText().then(text => /找不到该网页|抱歉，您访问的页面不存在/.test(text))) current.errors.push({ kind: 'route' })
      console.log(current.errors.length ? 'FAIL' : 'PASS', item.path, JSON.stringify(current.errors))
    }
    fs.writeFileSync(root + '/customer/native-ui-verification.json', JSON.stringify({ version: state.version, randomUUIDDisabled: true, count: results.length, results }, null, 2))
    assert.equal(results.filter(item => item.errors.length).length, 0, 'Native customer pages must load without JavaScript or API errors')
  } finally { await browser.close() }
})().catch(error => { console.error(error.message); process.exit(1) })
