// Rendering-only fixtures: never add, remove or change the real member's cart.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs')
const assert = require('node:assert/strict')

;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } })
  const page = await context.newPage(), checks = [], errors = [], writes = []
  const base = process.env.WORK_MALL_URL || 'http://localhost:8080/mall/?tenantId=164'
  const tenant = new URL(base).searchParams.get('tenantId') || '1'
  let quantity = 1
  const check = (name, condition = true) => {
    assert.ok(condition, name); checks.push(name); console.log('PASS', name)
  }
  const fixture = (route, data) => route.fulfill({
    status: 200, contentType: 'application/json', body: JSON.stringify({ code: 0, data })
  })
  await context.addInitScript(tenantId => {
    sessionStorage.setItem('work.mall.' + tenantId + '.session', JSON.stringify({ accessToken: 'rendering-fixture' }))
  }, tenant)
  await context.route('**/app-api/**', async route => {
    const request = route.request(), path = new URL(request.url()).pathname
    if (request.method() !== 'GET') {
      writes.push(path); return route.abort('blockedbyclient')
    }
    if (path === '/app-api/member/user/get') return fixture(route, { nickname: '角标布局测试', point: 0 })
    if (path === '/app-api/product/favorite/get-count') return fixture(route, 0)
    if (path === '/app-api/trade/cart/list') return fixture(route, {
      validList: quantity ? [{ id: 1, count: quantity, selected: true,
        spu: { id: 1, name: '角标布局测试商品' }, sku: { id: 1, price: 100, stock: 2000, properties: [] } }] : [],
      invalidList: []
    })
    const headers = { ...request.headers() }
    delete headers.authorization
    return route.continue({ headers })
  })
  page.on('pageerror', error => errors.push(error.message))
  const load = async () => {
    await page.goto(base)
    await page.locator('.desktop-member .member-welcome').waitFor({ state: 'attached' })
    await page.waitForFunction(() => document.querySelector('.desktop-member .member-welcome')?.textContent.includes('角标布局测试'))
    if (quantity) await page.locator('.tab-badge').waitFor()
  }
  const inspect = (root) => root.locator('.tab-badge').evaluate(badge => {
    const box = badge.getBoundingClientRect()
    const bar = badge.closest('.tabbar').getBoundingClientRect()
    const ancestors = []
    for (let parent = badge.parentElement; parent; parent = parent.parentElement) {
      const style = getComputedStyle(parent), area = parent.getBoundingClientRect()
      if (/hidden|clip|auto|scroll/.test(style.overflowX) && (box.left < area.left - 0.5 || box.right > area.right + 0.5)) ancestors.push(parent.tagName + ':x')
      if (/hidden|clip|auto|scroll/.test(style.overflowY) && (box.top < area.top - 0.5 || box.bottom > area.bottom + 0.5)) ancestors.push(parent.tagName + ':y')
    }
    const inset = 3
    const points = [[box.left + inset, box.top + inset], [box.right - inset, box.top + inset],
      [box.left + inset, box.bottom - inset], [box.right - inset, box.bottom - inset],
      [box.left + box.width / 2, box.top + box.height / 2]]
    const button = badge.closest('uni-button,button')
    return {
      text: badge.textContent.trim(), width: box.width, height: box.height, clippedBy: ancestors,
      withinBar: box.top >= bar.top && box.bottom <= bar.bottom && box.left >= bar.left && box.right <= bar.right,
      clickable: points.every(([x, y]) => button.contains(document.elementFromPoint(x, y))),
      noPageOverflow: document.documentElement.scrollWidth <= innerWidth
    }
  })
  try {
    for (const count of [1, 12, 99, 100, 1000]) {
      quantity = count; await load()
      for (const width of [360, 390, 430, 820, 1024, 1440]) {
        await page.setViewportSize({ width, height: 844 })
        const actual = await inspect(page)
        assert.equal(actual.text, count > 99 ? '99+' : String(count))
        assert.deepEqual(actual.clippedBy, [], JSON.stringify(actual))
        assert.ok(actual.withinBar && actual.clickable && actual.noPageOverflow, JSON.stringify(actual))
      }
      check(count + ' cart items: complete badge in six mobile/desktop sizes')
      if (count === 12) {
        await page.setViewportSize({ width: 390, height: 844 })
        await page.screenshot({ path: '.runtime/mall-cart-badge-mobile.png', animations: 'disabled' })
        await page.locator('.tabbar').getByRole('button').filter({ hasText: '购物车' }).click()
        await page.locator('.cart-card').waitFor()
        const actual = await inspect(page)
        check('active cart tab badge is not covered by checkout bar', actual.withinBar && actual.clickable && !actual.clippedBy.length)
        await page.locator('.tabbar').getByRole('button', { name: '首页', exact: true }).click()
        await page.locator('.product-card').first().waitFor()
      }
    }
    await page.setViewportSize({ width: 1440, height: 1000 })
    await page.screenshot({ path: '.runtime/mall-cart-badge-desktop.png', animations: 'disabled' })
    quantity = 12
    await page.route('**/mall-badge-fixture-host', route => route.fulfill({ contentType: 'text/html',
      body: '<html><body style="margin:0;padding:24px"><iframe title="手机预览" style="width:390px;height:844px;border:1px solid #ddd" src="' + base + '"></iframe></body></html>' }))
    await page.goto(new URL('/mall-badge-fixture-host', base).href)
    const frame = page.frameLocator('iframe')
    await frame.locator('.tab-badge').waitFor()
    const embedded = await inspect(frame)
    check('embedded phone preview retains the complete cart badge', embedded.withinBar && embedded.clickable && !embedded.clippedBy.length)
    await page.screenshot({ path: '.runtime/mall-cart-badge-embedded.png', animations: 'disabled' })
    quantity = 0; await load()
    await page.locator('.tabbar').getByRole('button').filter({ hasText: '购物车' }).click()
    await page.getByText('购物车还是空的', { exact: true }).waitFor()
    check('empty cart has no numeric badge', await page.locator('.tab-badge').count() === 0)
    check('no browser exceptions or business writes', errors.length === 0 && writes.length === 0)
    fs.writeFileSync('.runtime/mall-cart-badge-ui.json', JSON.stringify({ checks, errors, writes }, null, 2))
  } catch (error) {
    await page.screenshot({ path: '.runtime/mall-cart-badge-error.png', animations: 'disabled' }).catch(() => {})
    throw error
  } finally { await browser.close() }
})().catch(error => { console.error(error.stack); process.exitCode = 1 })
