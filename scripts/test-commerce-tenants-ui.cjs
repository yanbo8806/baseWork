const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1500, height: 1000 } })
  const entries = JSON.parse(fs.readFileSync('.runtime/module-tenants.json')).tenants
  const checks = [], errors = []
  const check = (name, ok) => { assert.ok(ok, name); checks.push(name); console.log('PASS', name) }
  try {
    for (const code of ['report', 'mall']) {
      const entry = entries.find(t => t.code === code), page = await context.newPage()
      page.on('pageerror', e => errors.push(e.message))
      await page.goto('http://localhost:8080/t/' + entry.id + '/login')
      await page.locator('.login-form input').nth(1).fill(entry.username)
      await page.locator('input[type=password]:visible').fill(entry.password)
      await page.getByRole('button', { name: '登录', exact: true }).click()
      await page.getByText('已开通能力', { exact: true }).waitFor({ timeout: 30000 })
      if (code === 'report') {
        await page.goto('http://localhost:8080/t/' + entry.id + '/report/center')
        await page.locator('.el-table__row').nth(23).waitFor()
        check('C enterprise can load its own report dataset', await page.locator('.el-table__row').count() === 24)
        await page.goto('http://localhost:8080/t/' + entry.id + '/report/templates')
        await page.frameLocator('iframe').getByRole('heading', { name: '模板市场', exact: true }).waitFor({ timeout: 35000 })
        check('C enterprise template menu loads inside host', true)
        await page.screenshot({ path: '.runtime/report-c-tenant.png', fullPage: true })
      } else {
        await page.goto('http://localhost:8080/t/' + entry.id + '/mall/demo')
        await page.getByRole('button', { name: '打开消费者商城', exact: true }).waitFor()
        await page.frameLocator('iframe').locator('.product-card').first().waitFor({ timeout: 20000 })
        check('A enterprise embeds its matching uni-app storefront', (await page.locator('iframe').getAttribute('src')).includes('tenantId=' + entry.id))
        await page.screenshot({ path: '.runtime/mall-admin-demo-entry.png', fullPage: true })
        await page.goto('http://localhost:8080/t/' + entry.id + '/mall/product/spu')
        await page.getByText('轻音无线键盘', { exact: true }).first().waitFor()
        check('A enterprise sees enriched native product management', true)
      }
    }
    check('no tenant UI exceptions', errors.length === 0)
    fs.writeFileSync('.runtime/commerce-tenants-ui.json', JSON.stringify({ checks, errors }, null, 2))
  } finally { await browser.close() }
})().catch(e => { console.error(e.stack); process.exit(1) })
