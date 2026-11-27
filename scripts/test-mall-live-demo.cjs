// Live local demonstration checkout. Own test order is always cancelled; pre-existing cart is restored.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'),
  assert = require('node:assert/strict')
const origin = 'http://localhost:8080'
const entry = JSON.parse(fs.readFileSync('.runtime/mall-demo.json', 'utf8')).tenants.find(
  (item) => item.tenantId === 164
)
const operator = JSON.parse(fs.readFileSync('.runtime/module-tenants.json', 'utf8')).tenants.find(
  (item) => item.id === 164
)
const checks = [],
  errors = [],
  failures = []
const check = (name, ok = true) => {
  assert.ok(ok, name)
  checks.push(name)
  console.log('PASS', name)
}
async function verify() {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } }),
    page = await context.newPage()
  let token,
    orderId,
    skuId,
    spuId,
    stock,
    cartSnapshot,
    restored = false
  const headers = () => ({
    'tenant-id': String(entry.tenantId),
    'Content-Type': 'application/json',
    terminal: '20',
    ...(token ? { Authorization: 'Bearer ' + token } : {}),
  })
  async function api(path, data, method = data ? 'POST' : 'GET') {
    const response = await context.request.fetch(origin + '/app-api' + path, {
      method,
      headers: headers(),
      data,
    })
    const result = await response.json()
    assert.equal(result.code, 0, path + ': ' + result.msg)
    return result.data
  }
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', async (response) => {
    const url = new URL(response.url())
    if (response.status() >= 400) failures.push({ path: url.pathname, status: response.status() })
    if (url.pathname.startsWith('/app-api/')) {
      const data = await response.json().catch(() => ({}))
      if (data.code) failures.push({ path: url.pathname, code: data.code })
    }
  })
  const button = (name) => page.getByRole('button', { name, exact: true })
  try {
    await page.goto(entry.url)
    await page.locator('.product-card').first().waitFor({ timeout: 30000 })
    await page.locator('.searchbar input').fill('键盘')
    await button('搜索').click()
    await page.waitForFunction(() => document.querySelectorAll('.product-card').length === 1)
    check('live catalog search finds the native keyboard')
    await page.locator('.product-card').click()
    await page.locator('.detail-title').waitFor()
    const originalPrice = await page.locator('.detail-price').innerText()
    await button('礼盒款').click()
    check(
      'live SKU selection changes the price',
      originalPrice !== (await page.locator('.detail-price').innerText())
    )
    await button('加入购物车').click()
    await page.locator('.login-form input').first().waitFor()
    await page.locator('.login-form input').nth(0).fill(entry.mobile)
    await page.locator('.login-form input').nth(1).fill(entry.password)
    const loginResponse = page.waitForResponse(
      (r) => new URL(r.url()).pathname === '/app-api/member/auth/login'
    )
    await button('登录商城').click()
    const login = await (await loginResponse).json()
    assert.equal(login.code, 0)
    token = login.data.accessToken
    await page.locator('.detail-title').waitFor()
    check('live independent member login resumes the selected SKU')
    const catalog = await api(
      '/product/spu/page?pageNo=1&pageSize=20&keyword=' + encodeURIComponent('键盘')
    )
    spuId = catalog.list[0].id
    const detail = await api('/product/spu/get-detail?id=' + spuId),
      selected = detail.skus.find((s) => s.properties.some((p) => p.valueName === '礼盒款'))
    skuId = selected.id
    stock = selected.stock
    assert.ok(stock > 0)
    const current = await api('/trade/cart/list')
    cartSnapshot = [...(current.validList || []), ...(current.invalidList || [])].map((row) => ({
      id: row.id,
      count: row.count,
      selected: row.selected,
      skuId: row.sku?.id || row.skuId,
    }))
    await button('加入购物车').click()
    await page.waitForFunction(() => document.querySelector('.mini-cart')?.textContent.match(/\d/))
    await button('购物车').click()
    await page.locator('.cart-card').first().waitFor()
    check('cart reads and persists the native added item')
    // Direct purchase tests exactly one selected item, leaving the presenters cart selections untouched.
    await page.locator('.cart-product-link').filter({ hasText: '轻音无线键盘' }).first().click()
    await button('礼盒款').click()
    const quoteResponse = page.waitForResponse(
      (r) => new URL(r.url()).pathname === '/app-api/trade/order/settlement'
    )
    await button('立即选购').click()
    const quote = await (await quoteResponse).json()
    assert.equal(quote.code, 0)
    check(
      'live checkout uses server price and pickup store',
      quote.data.price.payPrice === selected.price
    )
    await page.locator('.contact-fields input').nth(0).fill('明日演示联调')
    await page.locator('.order-summary input').fill('2026-11-19联调专用-自动取消-不付款')
    const creation = page.waitForResponse(
      (r) => new URL(r.url()).pathname === '/app-api/trade/order/create'
    )
    await button('提交演示订单').click()
    const created = await (await creation).json()
    assert.equal(created.code, 0)
    orderId = created.data.id
    await page.locator('.order-status').waitFor()
    let order = await api('/trade/order/get-detail?id=' + orderId + '&sync=false')
    check(
      'live order is unpaid and has no payment operation',
      order.status === 0 &&
        order.payStatus === false &&
        !(await page.getByRole('button', { name: /立即支付|确认支付/ }).count())
    )
    const adminLogin = await (
      await context.request.post(origin + '/admin-api/system/auth/login', {
        headers: { 'tenant-id': '164' },
        data: { username: operator.username, password: operator.password },
      })
    ).json()
    assert.equal(adminLogin.code, 0)
    const management = await (
      await context.request.get(origin + '/admin-api/trade/order/get-detail?id=' + orderId, {
        headers: { 'tenant-id': '164', Authorization: 'Bearer ' + adminLogin.data.accessToken },
      })
    ).json()
    assert.equal(management.code, 0)
    check(
      'management sees the same native order and amount',
      management.data.no === order.no && management.data.payPrice === quote.data.price.payPrice
    )
    check(
      'native order service deducts one item from inventory',
      (await api('/product/spu/get-detail?id=' + spuId)).skus.find((s) => s.id === skuId).stock ===
        stock - 1
    )
    await page.screenshot({
      path: '.runtime/mall-live-order-20261119.png',
      fullPage: true,
      animations: 'disabled',
    })
    await page.reload()
    await page.locator('.product-card').first().waitFor()
    await button('我的订单').click()
    await button('查看订单 ' + order.no).waitFor()
    check('new order and member session survive reload')
    await button('查看订单 ' + order.no).click()
    await button('取消演示订单').click()
    await page.locator('.uni-modal__btn_default').click()
    check(
      'rejecting cancellation keeps the live order unpaid',
      (await api('/trade/order/get-detail?id=' + orderId + '&sync=false')).status === 0
    )
    await button('取消演示订单').click()
    await page.locator('.uni-modal__btn_primary').click()
    await page.waitForFunction(() =>
      document.querySelector('.order-status')?.textContent.includes('已取消')
    )
    check(
      'confirmed cancellation updates the live order',
      (await api('/trade/order/get-detail?id=' + orderId + '&sync=false')).status === 40
    )
    check(
      'cancellation restores exact inventory',
      (await api('/product/spu/get-detail?id=' + spuId)).skus.find((s) => s.id === skuId).stock ===
        stock
    )
    for (const width of [360, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      check(
        width + 'px live order fits',
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
      )
    }
    await page.screenshot({
      path: '.runtime/mall-live-cancelled-20261119.png',
      fullPage: true,
      animations: 'disabled',
    })
    assert.deepEqual(errors, [])
    assert.deepEqual(failures, [])
    check('live checkout has no browser or API errors')
  } finally {
    try {
      if (token && orderId) {
        const order = await api('/trade/order/get-detail?id=' + orderId + '&sync=false')
        if (order?.status === 0 && !order.payStatus)
          await api('/trade/order/cancel?id=' + orderId, undefined, 'DELETE')
      }
      if (token && cartSnapshot) {
        const current = await api('/trade/cart/list'),
          rows = [...(current.validList || []), ...(current.invalidList || [])]
        const before = cartSnapshot.find((row) => row.skuId === skuId),
          added = rows.find((row) => (row.sku?.id || row.skuId) === skuId)
        if (before && added && before.count !== added.count)
          await api('/trade/cart/update-count', { id: added.id, count: before.count }, 'PUT')
        if (!before && added) await api('/trade/cart/delete?ids=' + added.id, undefined, 'DELETE')
        const after = await api('/trade/cart/list'),
          actual = [...(after.validList || []), ...(after.invalidList || [])].map((row) => ({
            id: row.id,
            count: row.count,
            selected: row.selected,
            skuId: row.sku?.id || row.skuId,
          }))
        assert.deepEqual(
          actual.sort((a, b) => a.id - b.id),
          cartSnapshot.sort((a, b) => a.id - b.id)
        )
        restored = true
        check('original member cart restored after verification')
      }
    } finally {
      fs.writeFileSync(
        '.runtime/mall-live-demo-20261119.json',
        JSON.stringify({ checks, errors, failures, orderId, cartRestored: restored }, null, 2)
      )
      await browser.close()
    }
  }
}
verify().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
