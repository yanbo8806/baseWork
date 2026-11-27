const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const page = await browser.newPage({ viewport: { width: 1500, height: 980 } })
  const failures = [], results = []
  page.on('pageerror', e => failures.push(e.message))
  page.on('response', async r => {
    if (r.status() >= 400) failures.push(r.status() + ' ' + r.url().split('?')[0])
    if (r.url().includes('/admin-api/report/')) {
      const body = await r.json().catch(() => ({}))
      if (body.code) failures.push(body.code + ' ' + body.msg)
    }
  })
  try {
    await page.goto('http://localhost:8080/t/1/login')
    await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(u => !u.pathname.endsWith('/login'), { timeout: 45000 })
    await page.goto('http://localhost:8080/t/1/report/go-view')
    await page.locator('iframe').waitFor({ timeout: 30000 })
    await page.waitForTimeout(3500)
    const frame = page.frames().find(f => f.url().includes('/go-view/'))
    results.push({ section: 'host', text: (await page.locator('body').innerText()).slice(-5000), frames: page.frames().map(f => f.url()) })
    if (frame) {
      results.push({ section: 'initial', text: (await frame.locator('body').innerText()).slice(0, 7000) })
      await page.screenshot({ path: '.runtime/report-before.png', fullPage: true })
      for (const route of ['/project/items', '/project/my-template', '/project/template-market']) {
        await frame.evaluate(route => { location.hash = route }, route)
        await page.waitForTimeout(1600)
        results.push({ route, url: frame.url(), text: (await frame.locator('body').innerText()).slice(0, 6000) })
      }
    }
    fs.writeFileSync('.runtime/report-menu-audit.json', JSON.stringify({ results, failures }, null, 2))
    console.log(JSON.stringify({ results, failures }, null, 2))
  } finally { await browser.close() }
})().catch(e => { console.error(e); process.exit(1) })
