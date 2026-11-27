// Read-only browser checks. Fault responses are intercepted in this isolated browser only.
const fs = require('node:fs')
const assert = require('node:assert/strict')
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const origin = 'http://localhost:8080', folder = '.runtime/government-screen/qa'
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1672, height: 941 } })
  const page = await context.newPage(), checks = [], errors = [], failedResources = []
  const account = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
  const receipt = JSON.parse(fs.readFileSync('.runtime/government-screen/saas.json', 'utf8'))
  const check = (name, condition = true) => { assert.ok(condition, name); checks.push(name); console.log('PASS', name) }
  page.on('pageerror', e => errors.push(e.message))
  page.on('response', r => { if (!new URL(r.url()).pathname.startsWith('/admin-api/') && r.status() >= 400) failedResources.push({ path: new URL(r.url()).pathname, status: r.status() }) })
  try {
    const anonymous = await context.request.get(origin + '/admin-api/work/screen-instances/' + receipt.id, { headers: { 'tenant-id': '1' } })
    check('Unauthenticated data request is rejected', (await anonymous.json()).code !== 0)
    await page.goto(origin + '/t/1/login')
    await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(u => !u.pathname.endsWith('/login'))
    // Install before the dashboard schedules its polling timer.
    await page.clock.install()
    await page.goto(receipt.url)
    await page.waitForFunction(() => document.querySelector('[data-testid=government-kpi-todayCases]')?.textContent.includes('28,430'))
    await page.getByTestId('government-point-qindu').focus()
    await page.keyboard.press('Enter')
    await page.getByRole('dialog', { name: '秦都区', exact: true }).waitFor()
    check('District selection works with keyboard')
    await page.getByRole('button', { name: '关闭详情', exact: true }).click()
    const fullscreen = page.getByRole('button', { name: '全屏', exact: true })
    await fullscreen.click({ force: true })
    check('Fullscreen control enters browser fullscreen', await page.evaluate(() => !!document.fullscreenElement))
    await page.evaluate(() => document.exitFullscreen())
    await page.emulateMedia({ reducedMotion: 'reduce' })
    await page.waitForFunction(() => document.querySelector('.safety-viewport')?.classList.contains('motion-stopped'))
    check('Reduced-motion preference pauses the screen', await page.locator('.safety-viewport').evaluate(el => el.classList.contains('motion-stopped')))
    await page.emulateMedia({ reducedMotion: 'no-preference' })
    await page.route('**/admin-api/work/screen-instances/' + receipt.id, route => route.fulfill({ json: { code: 500, msg: 'QA simulated service unavailable', data: null } }))
    await page.clock.fastForward(61000)
    await page.waitForFunction(() => document.querySelector('.safety-data-badge.error')?.textContent.includes('保留本实例上次有效值'))
    check('Temporary server failure keeps this instance values with a visible stale-data message', (await page.getByTestId('government-kpi-todayCases').innerText()).includes('28,430'))
    await page.unroute('**/admin-api/work/screen-instances/' + receipt.id)
    await page.route('**/admin-api/work/screen-instances/' + receipt.id, route => route.fulfill({ json: { code: 403, msg: 'QA simulated member withdrawal', data: null } }))
    await page.clock.fastForward(61000)
    await page.waitForFunction(() => document.querySelector('[data-testid=government-kpi-todayCases]')?.textContent.includes('--'))
    check('Access denial clears previously displayed data and points', await page.locator('.district-label').count() === 0)
    check('No JavaScript exceptions or failed static resources', !errors.length && !failedResources.length)
  } finally {
    fs.writeFileSync(folder + '/display-states.json', JSON.stringify({ checks, errors, failedResources, mode: 'actual deployed page with isolated fault-response interception', businessDataModified: false }, null, 2))
    await browser.close()
  }
})().catch(error => { console.error(error.stack); process.exitCode = 1 })
