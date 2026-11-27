const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } })
  const page = await context.newPage(), errors = [], checks = [], writes = []
  const member = JSON.parse(fs.readFileSync('.runtime/mall-demo.json', 'utf8')).tenants.find(t => t.tenantId === 164)
  const check = (name, value = true) => { assert.ok(value, name); checks.push(name); console.log('PASS', name) }
  page.on('pageerror', e => errors.push(e.message))
  try {
    await page.goto(member.url)
    await page.locator('.product-card').first().waitFor({ timeout: 25000 })
    await page.locator('.tabbar').getByRole('button', { name: '我的', exact: true }).click()
    await page.locator('.login-form input').nth(0).fill(member.mobile)
    await page.locator('.login-form input').nth(1).fill(member.password)
    await page.getByRole('button', { name: '登录商城', exact: true }).click()
    await page.locator('.member-header').waitFor({ timeout: 20000 })
    await context.route('**/app-api/**', route => {
      const request=route.request(), p=new URL(request.url()).pathname
      if (!['GET','HEAD'].includes(request.method()) && !p.startsWith('/app-api/member/auth/')) { writes.push(p); return route.abort('blockedbyclient') }
      return route.continue()
    })
    let release
    await page.route('**/app-api/trade/order/page**', async route => {
      const status = new URL(route.request().url()).searchParams.get('status')
      if (status === '0') await new Promise(resolve => { release=resolve })
      await route.fulfill({ json: { code: 0, data: { total: 1, list: [{ id: Number(status || 40) + 100, no: 'FILTER-' + (status || 40), status: Number(status || 40), items: [], productCount: 1, payPrice: 100 }] } } })
    })
    await page.getByText('我的订单', { exact: true }).first().click()
    await page.locator('.order-tabs').waitFor()
    await page.getByRole('button', { name: '待支付', exact: true }).click()
    await page.waitForTimeout(80)
    await page.getByRole('button', { name: '已取消', exact: true }).click()
    await page.getByText('FILTER-40', { exact: true }).waitFor()
    assert.ok(release); release(); await page.waitForTimeout(250)
    check('latest order tab and displayed results agree after out-of-order responses', (await page.locator('.order-card').innerText()).includes('FILTER-40') && !await page.getByText('FILTER-0', { exact: true }).count())
    await page.locator('.tabbar').getByRole('button', { name: '我的', exact: true }).click()
    await page.locator('.member-header').waitFor()
    await page.getByRole('button', { name: '退出会员登录', exact: true }).click()
    await page.locator('.product-card').first().waitFor()
    check('logout clears the cart badge and member content', await page.locator('.tab-badge').count() === 0 && await page.locator('.member-header').count() === 0)
    await page.locator('.tabbar').getByRole('button', { name: '我的', exact: true }).click()
    await page.locator('.login-title').waitFor()
    check('account page requests a new member login after logout')
    check('no browser exceptions or business data mutations', errors.length === 0 && writes.length === 0)
    fs.writeFileSync('.runtime/mall-async-ui.json', JSON.stringify({ checks, errors, writes }, null, 2))
  } finally { await browser.close() }
})().catch(e => { console.error(e.stack); process.exitCode=1 })
