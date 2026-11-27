const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1480, height: 980 } })
  const page = await context.newPage(), checks = [], errors = [], calls = []
  const check = (name, condition) => { assert.ok(condition, name); checks.push(name); console.log('PASS', name) }
  page.on('pageerror', e => errors.push(e.message))
  page.on('response', r => { if (r.url().includes('/system/auth/refresh-token')) calls.push(r.status()) })
  try {
    await page.goto('http://localhost:8080/t/1/login')
    await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(u => !u.pathname.endsWith('/login'), { timeout: 40000 })
    await page.goto('http://localhost:8080/t/1/report/go-view')
    const frameLocator = page.frameLocator('iframe')
    await frameLocator.getByText('全部项目', { exact: true }).waitFor({ timeout: 30000 })
    const frame = page.frames().find(f => f.url().includes('/go-view/'))
    await frameLocator.locator('.go-items-list-card').first().waitFor()
    await page.evaluate(() => { window.__reportSessionRefreshed = 0; window.addEventListener('work:tenant-change', () => { window.__reportSessionRefreshed++ }) })
    await frame.evaluate(() => {
      const key = 'work.goview.1.GO_SYSTEM', value = JSON.parse(sessionStorage.getItem(key))
      value.userInfo.userToken = 'expired-for-local-regression'
      sessionStorage.setItem(key, JSON.stringify(value))
      location.hash = '/project/my-template'
    })
    await frameLocator.getByRole('heading', { name: '我的模板', exact: true }).waitFor()
    await frameLocator.locator('.grid article').first().waitFor({ timeout: 30000 })
    check('expired GoView access token is refreshed and original request replayed', calls.length === 1 && calls[0] === 200)
    await page.waitForFunction(() => window.__reportSessionRefreshed > 0)
    check('refreshed session is synchronized to the trusted host', true)
    check('no token is exposed in embedded URL', !page.frames().some(f => /accessToken|refreshToken|Bearer/.test(f.url())))
    await frameLocator.getByText('全部项目', { exact: true }).click()
    await frameLocator.locator('.go-items-list-card').first().waitFor()
    check('project list still loads after token refresh', true)
    check('refresh does not throw browser exceptions', errors.length === 0)
    fs.writeFileSync('.runtime/report-session-ui.json', JSON.stringify({ checks, errors }, null, 2))
  } finally { await browser.close() }
})().catch(e => { console.error(e.stack); process.exit(1) })
