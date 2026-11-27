// Real H5 production bundle, isolated catalog and in-memory member cart.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname, '..')
const dist = path.join(root, 'app/yudao-mall-uniapp/dist/work-h5')
const adminDist = path.join(root, 'app/yudao-ui-admin-vue3/dist')
const output = path.join(root, '.runtime/mall-shopping-qa')
const origin = 'http://mall-ui.test'
const img = (key) => '/branding/assets/mall/' + key + '-0.svg'
const categories = ['办公数码', '品质生活', '文创礼赠', '健康出行', '智能家居', '园区设备'].map(
  (name, i) => ({
    id: i + 10,
    parentId: 1,
    name,
    picUrl: img(['keyboard', 'coffee', 'tea', 'backpack', 'socket', 'gateway'][i])
  })
)
const products = [
  ['keyboard', '轻音无线键盘', 23900],
  ['mouse', '静音无线鼠标', 8900],
  ['headphones', '舒适头戴耳机', 32900],
  ['lamp', '可调光桌面灯', 16900],
  ['cup', '随行真空保温杯', 9900],
  ['coffee', '手冲咖啡入门套组', 19900],
  ['diffuser', '木质香氛礼盒', 12900],
  ['tray', '桌面分格收纳盘', 5900],
  ['notebook', '灵感手账礼盒', 7900],
  ['tote', '城市漫步帆布袋', 6900],
  ['tea', '东方茶礼盒', 25900],
  ['bottle', '运动水瓶', 6500],
  ['gateway', '物联采集网关', 69900]
].map(([key, name, price], i) => ({
  id: i + 1,
  name,
  specType: true,
  introduction:
    ['双模连接 · 紧凑布局', '轻量机身 · 可调灵敏度', '柔软耳垫 · 折叠收纳', '三档色温 · 金属灯臂'][
      i
    ] || '',
  categoryId: 10 + Math.floor(i / 4),
  price,
  marketPrice: price + 3000,
  stock: i === 3 ? 0 : 9,
  picUrl: img(key),
  deliveryTypes: [2],
  salesCount: 100 - i
}))
const sku = (i, name, price, stock) => ({
  id: i,
  properties: [{ valueName: name }],
  price,
  marketPrice: price + 3000,
  stock,
  picUrl: img('keyboard')
})
const skus = [sku(21, '标准款', 23900, 4), sku(22, '体验款', 0, 2), sku(23, '礼盒款', 26900, 0)]
const sites = [
  { id: 1, name: '园区东门店', detailAddress: '创新路 8 号一层' },
  { id: 2, name: '园区西门店', detailAddress: '协作路 12 号一层' }
]
const assetTypes = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css',
  '.js': 'application/javascript',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.woff2': 'font/woff2'
}

async function verify() {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 920 } })
  const page = await context.newPage()
  const errors = [],
    calls = [],
    quotes = [],
    created = [],
    missing = []
  let rows = [],
    invalid = [],
    failQuote = false,
    session = false
  page.on('pageerror', (e) => errors.push(e.message))
  await context.route('**/*', async (route) => {
    const req = route.request(),
      url = new URL(req.url()),
      endpoint = url.pathname
    const reply = (data) => route.fulfill({ json: { code: 0, data } })
    if (url.origin !== origin) return route.abort()
    if (endpoint.startsWith('/admin-api/')) {
      if (endpoint.includes('/work/brand/'))
        return reply({
          schemaVersion: 1,
          name: '青禾工作台',
          shortName: '青禾',
          logoUrl: '/branding/assets/qinghe-logo.svg',
          tenantId: 164,
          tenantName: '青禾企业'
        })
      if (endpoint.endsWith('/work/deployment')) return reply({ mode: 'saas' })
      if (endpoint.endsWith('/system/tenant/get-id-by-name')) return reply(164)
      if (endpoint.endsWith('/system/auth/login'))
        return reply({ accessToken: 'admin-fixture', refreshToken: 'admin-refresh' })
      if (endpoint.endsWith('/system/auth/get-permission-info'))
        return reply({
          user: { id: 1, nickname: '运营人员' },
          permissions: [],
          roles: [],
          menus: [
            {
              id: 449,
              parentId: 0,
              name: '商城',
              path: '/mall',
              icon: 'ep:shop',
              visible: true,
              alwaysShow: true,
              children: [
                {
                  id: 970103,
                  parentId: 449,
                  name: '消费者商城',
                  path: 'demo',
                  component: 'mall/demo/index',
                  componentName: 'WorkMallDemo',
                  visible: true
                }
              ]
            }
          ]
        })
      if (endpoint.includes('unread-count')) return reply(0)
      return reply([])
    }
    if (!endpoint.startsWith('/app-api/')) {
      const location = endpoint.startsWith('/mall/')
        ? path.join(dist, endpoint.slice(6) || 'index.html')
        : endpoint.startsWith('/t/164/')
          ? path.join(adminDist, 'index.html')
          : endpoint.startsWith('/branding/')
            ? path.join(root, endpoint)
            : path.join(adminDist, endpoint)
      const allowed = [dist, adminDist, path.join(root, 'branding/assets')].some((folder) =>
        location.startsWith(folder + path.sep)
      )
      if (!allowed || !fs.existsSync(location)) {
        missing.push(endpoint)
        return route.fulfill({ status: 404, body: '' })
      }
      return route.fulfill({
        body: fs.readFileSync(location),
        contentType: assetTypes[path.extname(location)] || 'application/octet-stream'
      })
    }
    assert.equal(req.headers()['tenant-id'], '164')
    const api = endpoint.slice(8),
      query = url.searchParams,
      body = req.postDataJSON()
    calls.push({ api, query: Object.fromEntries(query), method: req.method() })
    if (api === '/product/category/list') return reply(categories)
    if (api === '/product/spu/page') {
      let list = products.filter(
        (p) =>
          (!query.get('categoryId') || p.categoryId === Number(query.get('categoryId'))) &&
          p.name.includes(query.get('keyword') || '')
      )
      if (query.get('sortField') === 'price')
        list.sort((a, b) => (a.price - b.price) * (query.get('sortAsc') === 'true' ? 1 : -1))
      const size = Number(query.get('pageSize')),
        offset = (Number(query.get('pageNo')) - 1) * size
      return reply({ list: list.slice(offset, offset + size), total: list.length })
    }
    if (api === '/product/spu/get-detail')
      return reply({
        ...products.find((p) => p.id === Number(query.get('id'))),
        skus,
        description: '可选规格以当前库存为准。'
      })
    if (api === '/member/auth/login') {
      session = true
      return reply({ accessToken: 'fixture', refreshToken: 'fixture-refresh' })
    }
    assert.ok(session && req.headers().authorization === 'Bearer fixture', api)
    if (api === '/member/user/get') return reply({ nickname: '体验会员', mobile: '13900000000' })
    if (api === '/product/favorite/exits' || api === '/product/favorite/get-count') return reply(0)
    if (api === '/trade/cart/list') return reply({ validList: rows, invalidList: invalid })
    if (api === '/trade/cart/add') {
      rows = [
        {
          id: 90,
          selected: true,
          count: body.count,
          spu: products[0],
          sku: { ...skus.find((s) => s.id === body.skuId) }
        }
      ]
      return reply(true)
    }
    if (api === '/trade/cart/update-count') {
      rows.find((r) => r.id === body.id).count = body.count
      return reply(true)
    }
    if (api === '/trade/cart/update-selected') {
      rows.filter((r) => body.ids.includes(r.id)).forEach((r) => (r.selected = body.selected))
      return reply(true)
    }
    if (api === '/trade/delivery/pick-up-store/list') return reply(sites)
    if (api === '/trade/order/settlement') {
      const site = Number(query.get('pickUpStoreId')),
        count = Number(query.get('items[0].count')),
        item = skus.find((s) => s.id === Number(query.get('items[0].skuId')))
      quotes.push({ site, count, sku: item.id, cartId: query.get('items[0].cartId') })
      if (failQuote) return route.fulfill({ json: { code: 400, msg: '门店核价暂不可用' } })
      const amount = item.price * count,
        discountPrice = site === 2 ? Math.min(100, amount) : 0
      return reply({
        items: [{ ...item, skuId: item.id, spuName: products[0].name, count }],
        price: {
          totalPrice: amount,
          payPrice: amount - discountPrice,
          deliveryPrice: 0,
          discountPrice
        }
      })
    }
    if (api === '/trade/order/create') {
      created.push(body)
      rows = []
      return reply({ id: 901 })
    }
    if (api === '/trade/order/get-detail')
      return reply({
        id: 901,
        no: 'UI-901',
        status: 0,
        receiverName: created[0].receiverName,
        receiverMobile: created[0].receiverMobile,
        items: [],
        payPrice: 47700
      })
    throw Error('Unexpected fixture request: ' + api)
  })
  const button = (name) => page.getByRole('button', { name, exact: true })
  const shot = async (name) => {
    await page.locator('uni-toast').first().waitFor({ state: 'hidden' })
    return page.screenshot({ path: path.join(output, name + '.png'), animations: 'disabled' })
  }
  const check = (name, result = true) => {
    assert.ok(result, name)
    console.log('PASS', name)
  }
  try {
    fs.mkdirSync(output, { recursive: true })
    await page.goto(origin + '/mall/?tenantId=164')
    await page.locator('.product-card').nth(11).waitFor()
    await shot('storefront-desktop')
    check(
      'the first product is visible on the desktop homepage',
      (await page.locator('.product-card').first().boundingBox()).y < 680
    )
    const search = page.locator('.searchbar input')
    await search.fill('键盘')
    await button('销量').click()
    await page.locator('.product-card').nth(11).waitFor()
    check(
      'a search draft does not affect sorting',
      !calls.at(-1).query.keyword && calls.at(-1).query.sortField === 'salesCount'
    )
    await button('搜索').click()
    await page.waitForFunction(() => document.querySelectorAll('.product-card').length === 1)
    check(
      'submitted search filters the catalog',
      (await page.locator('.product-card').innerText()).includes('键盘')
    )
    await button('清除筛选').click()
    await button('加载更多好物').click()
    await page.locator('.product-card').nth(12).waitFor()
    await page.locator('.product-card').first().click()
    await button('体验款').click()
    check(
      'zero-priced SKU is displayed without a fallback price',
      (await page.locator('.detail-price').innerText()) === '0.00'
    )
    check(
      'sold-out SKU cannot be selected',
      (await button('礼盒款 · 缺货').getAttribute('aria-disabled')) === 'true' ||
        (await button('礼盒款 · 缺货').evaluate((el) => el.hasAttribute('disabled')))
    )
    await button('返回').click()
    await page.locator('.product-card').nth(12).waitFor()
    check(
      'back restores the loaded catalog page',
      (await page.locator('.product-card').count()) === 13
    )
    await page.locator('.product-card').first().click()
    await button('加入购物车').click()
    await page.locator('.login-form input').first().fill('13900000000')
    await page.locator('.login-form input').nth(1).fill('ui-fixture')
    await button('登录商城').click()
    await page.locator('.detail-title').waitFor()
    await button('加入购物车').click()
    await page.waitForFunction(() =>
      document.querySelector('.mini-cart')?.textContent.includes('1')
    )
    rows[0].count = 5
    rows[0].sku.stock = 2
    await button('购物车').click()
    await page.getByText('仅剩 2 件，请调整数量').waitFor()
    const checkout = page.getByRole('button', { name: /去结算/ })
    check(
      'oversized selected cart rows block checkout',
      await checkout.evaluate(
        (el) => el.hasAttribute('disabled') || el.getAttribute('aria-disabled') === 'true'
      )
    )
    await button('调整为 2 件').click()
    await page.waitForFunction(() =>
      document.querySelector('.cart-checkout .accent')?.textContent.includes('478.00')
    )
    await shot('cart-desktop')
    await checkout.click()
    await page.locator('.submit-bar').getByText('¥478.00', { exact: true }).waitFor()
    check(
      'cart settlement carries the actual cart row and quantity',
      quotes.at(-1).cartId === '90' && quotes.at(-1).count === 2
    )
    await button('返回').click()
    await page.locator('.cart-card').waitFor()
    await checkout.click()
    await page.locator('.checkout-product').waitFor()
    failQuote = true
    await button('园区西门店').click()
    await button('重新核价').waitFor()
    check(
      'a failed store change removes the previous price',
      (await page.locator('.submit-bar').innerText()).includes('待核价') && !created.length
    )
    failQuote = false
    await button('重新核价').click()
    await page.waitForFunction(() =>
      document.querySelector('.submit-bar .accent')?.textContent.includes('477.00')
    )
    await shot('checkout-desktop')
    for (const width of [360, 390, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: 844 })
      check(
        width + 'px checkout fits viewport',
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
      )
    }
    await page.setViewportSize({ width: 390, height: 844 })
    await shot('checkout-mobile')
    const mobile = page.locator('.contact-fields input').nth(1),
      submit = button('提交演示订单')
    await mobile.fill('123')
    check(
      'invalid contact keeps submit disabled',
      await submit.evaluate(
        (el) => el.hasAttribute('disabled') || el.getAttribute('aria-disabled') === 'true'
      )
    )
    await mobile.fill('13900000000')
    await page.waitForFunction(
      () => !document.querySelector('.submit-bar [role="button"]')?.hasAttribute('disabled')
    )
    await submit.click()
    await page.locator('.order-status').waitFor({ timeout: 8000 })
    check(
      'the resulting unpaid order uses the quoted store once',
      created.length === 1 &&
        created[0].pickUpStoreId === 2 &&
        (await page.locator('.order-status').innerText()).includes('待支付')
    )
    invalid = [{ id: 91, spu: null, sku: null, count: 1 }]
    await button('前往购物车').click()
    await page.locator('.invalid-items').waitFor()
    check(
      'an invalid-only cart is distinct from an empty cart',
      (await page.getByText('购物车还是空的', { exact: true }).count()) === 0
    )
    await page.locator('.tabbar').getByRole('button', { name: '首页' }).click()
    await page.locator('.product-card').first().waitFor()
    await shot('storefront-mobile')
    await page.setViewportSize({ width: 1440, height: 960 })
    await page.goto(origin + '/t/164/mall/demo')
    await page.locator('.login-form input:visible').nth(1).fill('mall-operator')
    await page.locator('input[type="password"]:visible').fill('fixture-password')
    await button('登录').click()
    const frame = page.frameLocator('iframe[title="uni-app 消费者商城"]')
    await frame.locator('.product-card').first().waitFor()
    check(
      'admin preview uses the current tenant storefront',
      (await page.locator('.preview-stage iframe').getAttribute('src')) === '/mall/?tenantId=164'
    )
    await frame.locator('.searchbar input').fill('键盘')
    await page.getByText('宽屏预览', { exact: true }).click()
    check(
      'resizing preview preserves the embedded session and draft',
      (await frame.locator('.searchbar input').inputValue()) === '键盘' &&
        (await page.locator('.preview-stage iframe').boundingBox()).width > 900
    )
    check(
      'read-only operator has no management shortcuts',
      (await button('管理商品').count()) === 0 && (await button('订单管理').count()) === 0
    )
    await frame.locator('.searchbar input').fill('')
    await shot('workbench-preview')
    const nextWindow = page.waitForEvent('popup')
    await button('打开消费者商城').click()
    const storefront = await nextWindow
    await storefront.locator('.product-card').first().waitFor()
    check(
      'independent storefront opens with only the active tenant selector',
      new URL(storefront.url()).search === '?tenantId=164'
    )
    await storefront.close()
    assert.deepEqual(errors, [])
    assert.deepEqual(missing, [])
    console.log('PASS browser and local assets')
  } catch (error) {
    console.error({
      errors,
      missing,
      url: page.url(),
      recentCalls: calls.slice(-5).map((call) => call.api),
      creates: created.length,
      visible: (await page.locator('body').innerText()).slice(0, 600)
    })
    throw error
  } finally {
    await browser.close()
  }
}
verify().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
