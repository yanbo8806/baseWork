// Production H5 bundle with isolated, in-memory responses. No live service or member credentials.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname, '..')
const dist = path.join(root, 'app/yudao-mall-uniapp/dist/work-h5')
const output = path.join(root, '.runtime/mall-shopping-qa')
const origin = 'http://mall-orders.test'
const deferred = () => {
  let resolve
  const promise = new Promise((done) => {
    resolve = done
  })
  return { promise, resolve }
}
const picture = '/branding/assets/mall/keyboard-0.svg'
const product = {
  id: 1,
  name: '轻音无线键盘',
  picUrl: picture,
  stock: 5,
  price: 23900,
  categoryId: 10,
  deliveryTypes: [2],
  specType: true,
}
const sku = {
  id: 11,
  stock: 5,
  price: 23900,
  picUrl: picture,
  properties: [{ valueName: '标准款' }],
}
const item = {
  id: 1,
  skuId: 11,
  spuName: product.name,
  picUrl: picture,
  count: 1,
  payPrice: 23900,
  properties: sku.properties,
}
const timestamp = new Date(2026, 10, 19, 9, 5).getTime()
const orders = [
  {
    id: 101,
    no: 'QH202611190001',
    status: 0,
    deliveryType: 2,
    payStatus: false,
  },
  {
    id: 102,
    no: 'QH202611190002',
    status: 10,
    deliveryType: 2,
    payStatus: true,
  },
  {
    id: 103,
    no: 'QH202611190003',
    status: 10,
    deliveryType: 1,
    payStatus: true,
  },
  {
    id: 104,
    no: 'QH202611190004',
    status: 40,
    deliveryType: 2,
    payStatus: false,
  },
].map((order) => ({
  ...order,
  items: [item],
  productCount: 1,
  payPrice: 23900,
  createTime: timestamp,
  receiverName: '测试会员',
  receiverMobile: '13900000000',
  receiverAreaName: '测试园区',
  receiverDetailAddress: '创新路 8 号一层',
  userRemark: '隔离浏览器测试数据',
}))

async function verify() {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({
    viewport: { width: 1440, height: 960 },
  })
  const page = await context.newPage()
  const checks = [],
    errors = [],
    missing = [],
    unexpected = [],
    requests = [],
    cancellations = [],
    creates = []
  let rows = [],
    orderFailure = false,
    detailFailure = false,
    favoriteFailure = false,
    favoriteListFailure = false,
    uncertainCreate = false
  let nextOrdersGate, nextDetailGate, favoriteGate
  const check = (name, value = true) => {
    assert.ok(value, name)
    checks.push(name)
    console.log('PASS', name)
  }
  page.on('pageerror', (e) => errors.push(e.message))
  await context.addInitScript(() =>
    sessionStorage.setItem(
      'work.mall.164.session',
      JSON.stringify({
        accessToken: 'order-fixture',
        refreshToken: 'fixture-refresh',
      })
    )
  )
  await context.route('**/*', async (route) => {
    const request = route.request(),
      url = new URL(request.url()),
      endpoint = url.pathname
    const reply = (data) => route.fulfill({ json: { code: 0, data } })
    const fail = (message) => route.fulfill({ json: { code: 503, msg: message } })
    if (url.origin !== origin) {
      unexpected.push(request.url())
      return route.abort()
    }
    if (endpoint === '/admin-api/work/brand/public')
      return reply({
        shortName: '青禾',
        logoUrl: '/branding/assets/qinghe-logo.svg',
      })
    if (!endpoint.startsWith('/app-api/')) {
      const file = endpoint.startsWith('/mall/')
        ? path.resolve(dist, endpoint.slice(6) || 'index.html')
        : path.resolve(root, '.' + endpoint)
      if (
        ![dist, path.join(root, 'branding/assets')].some((folder) =>
          file.startsWith(folder + path.sep)
        ) ||
        !fs.existsSync(file)
      ) {
        missing.push(endpoint)
        return route.fulfill({ status: 404, body: '' })
      }
      const types = {
        '.html': 'text/html; charset=utf-8',
        '.css': 'text/css',
        '.js': 'application/javascript',
        '.svg': 'image/svg+xml',
        '.png': 'image/png',
      }
      return route.fulfill({
        body: fs.readFileSync(file),
        contentType: types[path.extname(file)] || 'application/octet-stream',
      })
    }
    const api = endpoint.slice(8),
      query = url.searchParams,
      body = request.postDataJSON()
    requests.push({
      api,
      method: request.method(),
      query: Object.fromEntries(query),
    })
    assert.equal(request.headers()['tenant-id'], '164')
    assert.equal(request.headers().authorization, 'Bearer order-fixture')
    if (api === '/product/category/list')
      return reply([{ id: 10, parentId: 1, name: '办公数码', picUrl: picture }])
    if (api === '/product/spu/page') return reply({ list: [product], total: 1 })
    if (api === '/product/spu/get-detail') return reply({ ...product, skus: [sku] })
    if (api === '/member/user/get') return reply({ nickname: '测试会员', mobile: '13900000000' })
    if (api === '/product/favorite/get-count') return reply(1)
    if (api === '/product/favorite/exits') {
      const gate = favoriteGate
      favoriteGate = undefined
      if (gate) {
        gate.started.resolve()
        await gate.release.promise
      }
      return favoriteFailure ? fail('收藏状态暂不可用') : reply(true)
    }
    if (api === '/product/favorite/page')
      return favoriteListFailure
        ? fail('收藏暂不可用')
        : reply({
            list: [{ ...product, spuId: 1, spuName: product.name }],
            total: 1,
          })
    if (api === '/trade/cart/list') return reply({ validList: rows, invalidList: [] })
    if (api === '/trade/cart/add') {
      rows = [{ id: 90, spu: product, sku, count: body.count, selected: true }]
      return reply(true)
    }
    if (api === '/trade/order/page') {
      const filtered = orders
        .filter((order) => !query.get('status') || order.status === Number(query.get('status')))
        .map((order) => ({ ...order }))
      const gate = nextOrdersGate
      nextOrdersGate = undefined
      if (gate) {
        gate.started.resolve()
        await gate.release.promise
      }
      return orderFailure
        ? fail('订单服务暂不可用，请稍后重试')
        : reply({ list: filtered, total: filtered.length })
    }
    if (api === '/trade/order/get-detail') {
      const gate = nextDetailGate
      nextDetailGate = undefined
      if (gate) {
        gate.started.resolve()
        await gate.release.promise
      }
      assert.equal(query.get('sync'), 'false')
      return detailFailure
        ? fail('订单详情暂不可用')
        : reply(orders.find((order) => order.id === Number(query.get('id'))))
    }
    if (api === '/trade/order/cancel') {
      assert.equal(request.method(), 'DELETE')
      cancellations.push(query.get('id'))
      const order = orders.find((order) => order.id === Number(query.get('id')))
      assert.equal(order.status, 0)
      order.status = 40
      order.cancelTime = timestamp + 60000
      return reply(true)
    }
    if (api === '/trade/delivery/pick-up-store/list')
      return reply([
        { id: 1, name: '园区东门店', detailAddress: '创新路 8 号一层' },
        { id: 2, name: '园区西门店', detailAddress: '协作路 12 号' },
      ])
    if (api === '/trade/order/settlement')
      return reply({
        items: [item],
        price: {
          totalPrice: 23900,
          payPrice: 23900,
          deliveryPrice: 0,
          discountPrice: 0,
        },
      })
    if (api === '/trade/order/create') {
      creates.push(body)
      return uncertainCreate
        ? route.fulfill({
            status: 503,
            json: { code: 500, msg: '服务暂不可用' },
          })
        : reply({ id: 101 })
    }
    unexpected.push(api)
    return route.fulfill({
      status: 501,
      json: { code: 501, msg: 'Unexpected fixture request' },
    })
  })
  const button = (name) => page.getByRole('button', { name, exact: true })
  const disabled = (locator) =>
    locator.evaluate(
      (el) => el.hasAttribute('disabled') || el.getAttribute('aria-disabled') === 'true'
    )
  const shot = async (name) => {
    await page.locator('uni-toast').first().waitFor({ state: 'hidden' })
    await page.screenshot({
      path: path.join(output, name + '.png'),
      animations: 'disabled',
    })
  }
  const gate = () => ({ started: deferred(), release: deferred() })
  try {
    fs.mkdirSync(output, { recursive: true })
    await page.goto(origin + '/mall/?tenantId=164')
    await page.locator('.product-card').waitFor()
    await button('我的订单').click()
    await page.locator('.order-card').nth(3).waitFor()
    check(
      'order cards distinguish pickup and courier states',
      (await page.locator('.order-badge').allTextContents()).includes('待自提') &&
        (await page.locator('.order-badge').allTextContents()).includes('待发货')
    )
    check(
      'native timestamps render as dates',
      (await page.locator('.order-card').first().innerText()).includes('2026-11-19 09:05')
    )
    for (const width of [360, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      check(
        width + 'px order list fits viewport',
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
      )
      check(
        width + 'px exposes all six order filters',
        await page.locator('.order-tabs').evaluate(el => el.scrollWidth <= el.clientWidth + 1)
      )
      const boxes = await page.locator('.order-card').evaluateAll((elements) =>
        elements.map((el) => {
          const b = el.getBoundingClientRect()
          return { left: b.left, right: b.right, top: b.top, width: b.width }
        })
      )
      check(
        width + 'px cards remain readable',
        boxes.every((b) => b.width >= 280 && b.left >= 0 && b.right <= width)
      )
      check(
        width + 'px cards do not inherit obsolete outer margins',
        await page
          .locator('.order-card')
          .first()
          .evaluate(
            (el) =>
              getComputedStyle(el).marginTop === '0px' &&
              getComputedStyle(el).marginBottom === '0px'
          )
      )
      if (width === 1440)
        check(
          'desktop order list uses two columns',
          Math.abs(boxes[0].top - boxes[1].top) < 1 && boxes[0].left !== boxes[1].left
        )
      if (width === 390 || width === 1440) await shot('orders-' + width)
    }
    const firstGate = gate()
    nextOrdersGate = firstGate
    await button('待支付').click()
    await firstGate.started.promise
    await page.locator('.order-list-loading').waitFor()
    check(
      'changing the filter removes stale cards while loading',
      (await page.locator('.order-card').count()) === 0 &&
        !(await page.getByText('暂无该状态的订单', { exact: true }).count())
    )
    await button('已取消').click()
    await page.getByText('QH202611190004', { exact: true }).waitFor()
    firstGate.release.resolve()
    await page.waitForTimeout(150)
    check(
      'late filter results cannot replace the active cancelled filter',
      (await page.locator('.order-card').count()) === 1 &&
        (await page.locator('.order-card').innerText()).includes('QH202611190004')
    )
    orderFailure = true
    await button('刷新订单').click()
    await page.locator('.order-list-error').waitFor()
    check(
      'failed order reads show a retry rather than an empty list',
      (await page.locator('.order-card').count()) === 0 && (await button('重试订单').count()) === 1
    )
    orderFailure = false
    await button('重试订单').click()
    await page.locator('.order-card').waitFor()
    await button('待收货').click()
    await page.getByText('暂无该状态的订单', { exact: true }).waitFor()
    check(
      'a genuine empty filter offers return to all orders',
      (await button('查看全部订单').count()) === 1
    )
    await button('查看全部订单').click()
    await page.locator('.order-card').nth(3).waitFor()
    detailFailure = true
    await button('查看订单 QH202611190001').click()
    await page.locator('.order-detail-error').waitFor()
    check(
      'detail failure is recoverable without stale order controls',
      (await button('取消演示订单').count()) === 0
    )
    detailFailure = false
    await button('重新读取订单').click()
    await page.locator('.order-status').waitFor()
    for (const width of [360, 390, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      check(
        width + 'px order detail fits viewport',
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
      )
      if (width === 1440) {
        const a = await page.locator('.order-item-panel').boundingBox(),
          b = await page.locator('.order-info-panel').boundingBox()
        check(
          'desktop detail separates items and order information',
          Math.abs(a.y - b.y) < 1 && b.x > a.x
        )
      }
      if (width === 390 || width === 1440) await shot('order-detail-' + width)
    }
    await button('取消演示订单').click()
    await page.locator('.uni-modal').waitFor()
    check(
      'cancel confirmation identifies the exact order',
      (await page.locator('.uni-modal__bd').innerText()).includes('QH202611190001')
    )
    await page.locator('.uni-modal__btn_default').click()
    await page.locator('.uni-modal').waitFor({ state: 'hidden' })
    check('keeping the order sends no cancellation', cancellations.length === 0)
    await button('取消演示订单').click()
    detailFailure = true
    await page.locator('.uni-modal__btn_primary').click()
    await page.locator('.order-refresh-warning').waitFor()
    check(
      'successful cancellation remains visible when detail reload fails',
      cancellations.length === 1 &&
        (await page.locator('.order-status').innerText()).includes('已取消') &&
        (await button('取消演示订单').count()) === 0
    )
    await shot('order-cancelled-refresh-error')
    detailFailure = false
    await button('刷新状态').click()
    await page.getByText('取消时间', { exact: true }).waitFor()
    await button('查看全部订单').click()
    await page.locator('.order-card').nth(3).waitFor()
    await button('查看订单 QH202611190003').click()
    await page.locator('.order-info-panel').waitFor()
    check(
      'courier orders show actual delivery type and address',
      (await page.locator('.order-info-panel').innerText()).includes('快递配送') &&
        (await page.getByText('收货地址', { exact: true }).count()) === 1
    )
    await button('查看全部订单').click()
    await page.locator('.order-card').nth(3).waitFor()
    const delayed = gate()
    nextDetailGate = delayed
    await button('查看订单 QH202611190002').click()
    await delayed.started.promise
    await button('前往购物车').click()
    await page.locator('.page-cart').waitFor()
    delayed.release.resolve()
    await page.waitForTimeout(150)
    check(
      'late order details cannot reopen after leaving',
      (await page.locator('.page-cart').count()) === 1 &&
        (await page.locator('.order-status').count()) === 0
    )
    await page.locator('.tabbar').getByRole('button', { name: '首页', exact: true }).click()
    await page.locator('.product-card').waitFor()
    const slowFavorite = gate()
    favoriteGate = slowFavorite
    await page.locator('.product-card').click()
    await slowFavorite.started.promise
    check(
      'slow optional favorite state does not block cart actions',
      !(await disabled(button('加入购物车')))
    )
    await button('加入购物车').click()
    await page.waitForFunction(() =>
      document.querySelector('.mini-cart')?.textContent.includes('1')
    )
    favoriteFailure = true
    slowFavorite.release.resolve()
    await button('重试收藏状态').waitFor()
    check(
      'unknown favorite state offers a read retry without guessing a mutation',
      !requests.some(
        (r) => r.api === '/product/favorite/create' || r.api === '/product/favorite/delete'
      )
    )
    favoriteFailure = false
    await button('重试收藏状态').click()
    await button('已收藏').waitFor()
    await button('立即选购').click()
    await page.locator('.checkout-product').waitFor()
    uncertainCreate = true
    await button('提交演示订单').click()
    await page
      .getByText('提交结果待确认，请先在「我的订单」核对，勿重复下单。', {
        exact: true,
      })
      .waitFor()
    check(
      'uncertain creation disables submission and removes requote',
      creates.length === 1 &&
        (await disabled(button('提交演示订单'))) &&
        (await button('重新核价').count()) === 0
    )
    check('uncertain creation offers order lookup', (await button('查看我的订单').count()) === 1)
    await button('查看我的订单').click()
    await page.locator('.order-card').nth(3).waitFor()
    await page.locator('.tabbar').getByRole('button', { name: '我的', exact: true }).click()
    await page.locator('.member-header').waitFor()
    favoriteListFailure = true
    await page.getByText('我的收藏', { exact: true }).click()
    await page.getByText('收藏暂未加载成功', { exact: true }).waitFor()
    check(
      'failed favorite list is not shown as empty',
      (await page.getByText('喜欢的好物，先收藏起来', { exact: true }).count()) === 0
    )
    favoriteListFailure = false
    await button('重试收藏').click()
    await page.locator('.product-card').waitFor()
    check('favorite retry recovers the list')
    assert.deepEqual(errors, [])
    assert.deepEqual(missing, [])
    assert.deepEqual(unexpected, [])
    check('no browser exceptions, missing assets or unexpected requests')
    fs.writeFileSync(
      path.join(output, 'order-flow.json'),
      JSON.stringify(
        {
          checks,
          errors,
          missing,
          unexpected,
          cancellations,
          createAttempts: creates.length,
        },
        null,
        2
      )
    )
  } catch (error) {
    console.error({
      errors,
      missing,
      unexpected,
      requests: requests.slice(-6),
      visible: (await page.locator('body').innerText()).slice(0, 1400),
    })
    await page.screenshot({ path: path.join(output, 'order-flow-failure.png') }).catch(() => {})
    throw error
  } finally {
    await browser.close()
  }
}
verify().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
