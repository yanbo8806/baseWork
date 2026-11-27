// The shipped store/controller runs with deferred API responses; no member data is mutated.
const { test } = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs'),
  vm = require('node:vm')
const ts = require('../app/yudao-ui-admin-vue3/node_modules/typescript')
const vue = require('../app/yudao-mall-uniapp/node_modules/vue')
function setup(handler, confirm = async () => false) {
  const session = vue.reactive({
    accessToken: 'member-a',
    refreshToken: 'refresh-a',
  })
  const pending = [],
    storage = new Map(),
    notices = [],
    modals = []
  const mocks = {
    vue,
    './api': {
      api: async (url, data, method) => {
        pending.push({ url, data, method })
        return handler(url, data, method)
      },
      session,
      memberContext: () => session.accessToken || null,
      saveSession(value) {
        for (const k of Object.keys(session)) delete session[k]
        Object.assign(session, value)
      },
      loadBrand: async () => ({}),
      tenant: '164',
    },
    './utils.mjs': require('../app/yudao-mall-uniapp/work-src/utils.mjs'),
  }
  const code = ts.transpileModule(
    fs.readFileSync('app/yudao-mall-uniapp/work-src/useShop.js', 'utf8'),
    {
      compilerOptions: {
        module: ts.ModuleKind.CommonJS,
        target: ts.ScriptTarget.ES2022,
      },
    }
  ).outputText
  const exports = {}
  vm.runInNewContext(code, {
    exports,
    require: (name) => mocks[name],
    console,
    setTimeout,
    clearTimeout,
    localStorage: {
      getItem: (k) => storage.get(k),
      setItem: (k, v) => storage.set(k, v),
      removeItem: (k) => storage.delete(k),
    },
    uni: {
      showToast(options) {
        notices.push(options.title)
      },
      showModal(options) {
        modals.push(options)
        Promise.resolve(confirm(options)).then((value) =>
          options.success({ confirm: value, cancel: !value })
        )
      },
    },
    window: { scrollTo() {} },
  })
  return { shop: exports.useShop(), pending, session, notices, modals }
}
const deferred = () => {
  let resolve, reject
  const promise = new Promise((yes, no) => {
    resolve = yes
    reject = no
  })
  return { promise, resolve, reject }
}

test('a fresh login clears the old member cart even when preloading fails', async () => {
  const h = setup(async (url) => {
    if (url === '/member/auth/login') return { accessToken: 'member-b', refreshToken: 'refresh-b' }
    if (url === '/member/user/get') return { nickname: '新会员' }
    if (url === '/trade/cart/list') throw new Error('购物车暂不可用')
    return 0
  })
  h.shop.cart.value = [{ id: 9, count: 2, sku: { id: 1, price: 300 }, spu: { id: 1 } }]
  delete h.session.accessToken
  delete h.session.refreshToken
  await h.shop.navigate('cart')
  h.shop.login.mobile = '13900000000'
  h.shop.login.password = 'fixture'
  await h.shop.doLogin()
  assert.equal(h.shop.page.value, 'cart')
  assert.equal(h.shop.cart.value.length, 0)
  assert.equal(h.shop.cartError.value, '购物车暂不可用')
})

test('a definitive missing detail clears cached order controls', async () => {
  const h = setup(async () => null)
  h.shop.page.value = 'order'
  h.shop.order.value = { id: 10, status: 0 }
  await h.shop.showOrder({ id: 10 })
  assert.equal(h.shop.order.value, null)
  assert.match(h.shop.orderError.value, /不存在/)
})

test('malformed member list responses become recoverable errors', async () => {
  const h = setup(async () => ({ total: 1 }))
  h.shop.page.value = 'orders'
  await h.shop.loadOrders()
  assert.equal(h.shop.orders.value.length, 0)
  assert.match(h.shop.ordersError.value, /信息不完整/)
  await h.shop.loadFavorites()
  assert.equal(h.shop.favorites.value.length, 0)
  assert.match(h.shop.favoritesError.value, /信息不完整/)
})
test('the latest order filter wins while a preceding request is still running', async () => {
  let release, started
  const ready = new Promise((resolve) => {
    started = resolve
  })
  const h = setup(async (url, data) => {
    if (url === '/trade/order/page') {
      if (data.status === 0) {
        started()
        await new Promise((resolve) => {
          release = resolve
        })
      }
      return { total: 1, list: [{ id: data.status, status: data.status }] }
    }
    return {}
  })
  h.shop.page.value = 'orders'
  const first = h.shop.filterOrders(0)
  await ready
  await h.shop.filterOrders(40)
  release()
  await first
  assert.equal(h.shop.orderStatus.value, 40)
  assert.equal(h.shop.orders.value[0].status, 40)
})
test('late cart data cannot return after member logout', async () => {
  let release, started
  const ready = new Promise((resolve) => {
    started = resolve
  })
  const h = setup(async (url) => {
    if (url === '/trade/cart/list') {
      started()
      await new Promise((resolve) => {
        release = resolve
      })
      return {
        validList: [{ id: 1, count: 7, selected: true, sku: { price: 100 } }],
      }
    }
    if (url === '/member/auth/logout') return true
    return {}
  })
  const opening = h.shop.navigate('cart')
  await ready
  await h.shop.logout()
  release()
  await opening
  assert.equal(h.shop.cart.value.length, 0)
  assert.equal(h.shop.cartCount.value, 0)
  assert.equal(h.shop.page.value, 'home')
})
test('a delayed product response does not reopen detail after navigating away', async () => {
  let release, started
  const ready = new Promise((resolve) => {
    started = resolve
  })
  const h = setup(async (url) => {
    if (url === '/product/spu/get-detail') {
      started()
      await new Promise((resolve) => {
        release = resolve
      })
      return { id: 1, categoryId: 1, skus: [{ id: 10, stock: 5 }] }
    }
    if (url === '/product/spu/page') return { total: 0, list: [] }
    if (url === '/product/favorite/exits') return false
    return {}
  })
  const opening = h.shop.showProduct({ id: 1 })
  await ready
  await h.shop.navigate('home')
  release()
  await opening
  assert.equal(h.shop.page.value, 'home')
})

test('editing the search draft does not change the query used for later pages', async () => {
  const h = setup(async (url, data) => ({
    total: 25,
    list: [{ id: data.pageNo }],
  }))
  await h.shop.submitSearch('  键盘  ')
  h.shop.keyword.value = '耳机'
  h.shop.sort.value = 'sales'
  await h.shop.search()
  await h.shop.search(true)
  assert.deepEqual(
    h.pending.map((call) => call.data.keyword),
    ['键盘', '键盘', '键盘']
  )
  assert.equal(h.pending.at(-1).data.sortField, 'salesCount')
  assert.equal(h.pending.at(-1).data.sortAsc, false)
  assert.equal(h.pending.at(-1).data.pageNo, 2)
})

test('only the latest pickup quote may enable creation, including after an error and retry', async () => {
  const quotes = new Map()
  const h = setup(async (url, data) => {
    if (url.endsWith('/pick-up-store/list')) return [{ id: 1 }, { id: 2 }, { id: 3 }]
    if (url === '/member/user/get') return { nickname: '会员', mobile: '13900000000' }
    if (url === '/trade/order/settlement')
      return new Promise((resolve, reject) => quotes.set(data.pickUpStoreId, { resolve, reject }))
    if (url === '/trade/order/create') return { id: 77 }
    if (url === '/trade/order/get-detail') return { id: 77, status: 0 }
    return { validList: [], invalidList: [] }
  })
  h.shop.page.value = 'detail'
  h.shop.selectedSku.value = { id: 11, stock: 5 }
  const initial = h.shop.checkout(true)
  while (!quotes.has(1)) await new Promise((resolve) => setImmediate(resolve))
  const second = h.shop.changeStore(2)
  const last = h.shop.changeStore(3)
  quotes.get(3).reject(new Error('门店暂停自提'))
  await last
  const quote = (payPrice) => ({ items: [{ skuId: 11 }], price: { payPrice } })
  quotes.get(1).resolve(quote(100))
  quotes.get(2).resolve(quote(200))
  await Promise.all([initial, second])
  assert.equal(h.shop.quoteError.value, '门店暂停自提')
  assert.equal(h.shop.canSubmit.value, false)
  await h.shop.submitOrder()
  assert.ok(!h.pending.some((call) => call.url === '/trade/order/create'))
  const retry = h.shop.refreshQuote()
  quotes.get(3).resolve(quote(300))
  await retry
  assert.equal(h.shop.settlement.value.price.payPrice, 300)
  h.shop.receiver.mobile = '123'
  assert.equal(h.shop.canSubmit.value, false)
  h.shop.receiver.mobile = '13900000000'
  assert.equal(h.shop.canSubmit.value, true)
  await Promise.all([h.shop.submitOrder(), h.shop.submitOrder()])
  const creates = h.pending.filter((call) => call.url === '/trade/order/create')
  assert.equal(creates.length, 1)
  assert.equal(creates[0].data.pickUpStoreId, 3)
  assert.equal(h.shop.page.value, 'order')
})

test('back from checkout invalidates a pending quote and preserves the selected SKU', async () => {
  let release, began
  const ready = new Promise((resolve) => {
    began = resolve
  })
  const h = setup(async (url) => {
    if (url.endsWith('/pick-up-store/list')) return [{ id: 1 }]
    if (url === '/trade/order/settlement') {
      began()
      return new Promise((resolve) => {
        release = resolve
      })
    }
    return { nickname: '会员', mobile: '13900000000' }
  })
  h.shop.page.value = 'detail'
  h.shop.selectedSku.value = { id: 11, stock: 4 }
  h.shop.count.value = 2
  const opening = h.shop.checkout(true)
  await ready
  await h.shop.back()
  release({ items: [{ skuId: 11 }], price: { payPrice: 240 } })
  await opening
  assert.equal(h.shop.page.value, 'detail')
  assert.equal(h.shop.settlement.value, null)
  assert.equal(h.shop.count.value, 2)
})

test('order tabs clear old rows while loading and distinguish errors from an empty result', async () => {
  const result = deferred()
  const h = setup(async () => result.promise)
  h.shop.page.value = 'orders'
  h.shop.orders.value = [{ id: 1, status: 0 }]
  const request = h.shop.filterOrders(40)
  assert.equal(h.shop.orders.value.length, 0)
  assert.equal(h.shop.ordersLoading.value, true)
  result.reject(new Error('订单暂不可用'))
  await request
  assert.equal(h.shop.ordersLoading.value, false)
  assert.equal(h.shop.ordersError.value, '订单暂不可用')
})

test('late order detail cannot reopen after navigating away', async () => {
  const result = deferred()
  const h = setup(async (url) =>
    url === '/trade/order/get-detail' ? result.promise : { list: [], total: 0 }
  )
  h.shop.page.value = 'orders'
  const request = h.shop.showOrder({ id: 10 })
  await h.shop.navigate('home')
  result.resolve({ id: 10, status: 0 })
  await request
  assert.equal(h.shop.page.value, 'home')
  assert.equal(h.shop.order.value, null)
})

test('cancelling the confirmation never sends an order cancellation', async () => {
  const h = setup(async () => true)
  h.shop.page.value = 'order'
  h.shop.order.value = { id: 10, no: 'ORDER-10', status: 0 }
  await h.shop.cancelOrder()
  assert.equal(h.modals.length, 1)
  assert.equal(h.pending.length, 0)
})

test('leaving an open cancel confirmation invalidates its authorization', async () => {
  const result = deferred()
  const h = setup(
    async () => ({ list: [], total: 0 }),
    () => result.promise
  )
  h.shop.page.value = 'order'
  h.shop.order.value = { id: 10, no: 'ORDER-10', status: 0 }
  const request = h.shop.cancelOrder()
  await h.shop.navigate('home')
  result.resolve(true)
  await request
  assert.ok(!h.pending.some((call) => call.method === 'DELETE'))
})

test('successful login is not undone by a failed cart preload', async () => {
  const h = setup(async (url) => {
    if (url === '/member/auth/login') return { accessToken: 'member-b', refreshToken: 'refresh-b' }
    if (url === '/member/user/get') return { nickname: '新会员' }
    if (url === '/trade/cart/list') throw new Error('购物车暂不可用')
    return { list: [], total: 0 }
  })
  delete h.session.accessToken
  delete h.session.refreshToken
  await h.shop.navigate('mine')
  h.shop.login.mobile = '13900000000'
  h.shop.login.password = 'fixture'
  await h.shop.doLogin()
  assert.equal(h.shop.page.value, 'mine')
  assert.equal(h.shop.user.value.nickname, '新会员')
  assert.equal(h.shop.cartError.value, '购物车暂不可用')
  assert.equal(h.shop.login.password, '')
})

test('leaving the login page discards a late login response', async () => {
  const result = deferred()
  const h = setup(async (url) =>
    url === '/member/auth/login' ? result.promise : { list: [], total: 0 }
  )
  delete h.session.accessToken
  delete h.session.refreshToken
  await h.shop.navigate('mine')
  h.shop.login.mobile = '13900000000'
  h.shop.login.password = 'fixture'
  const request = h.shop.doLogin()
  await h.shop.navigate('home')
  result.resolve({ accessToken: 'late', refreshToken: 'late' })
  await request
  assert.equal(h.shop.page.value, 'home')
  assert.equal(h.session.accessToken, undefined)
})

test('secondary product metadata does not hold the cart action lock', async () => {
  const result = deferred()
  const h = setup(async (url) => {
    if (url === '/product/spu/get-detail') return { id: 1, skus: [{ id: 11, stock: 3 }] }
    if (url === '/product/favorite/exits') return result.promise
    return { list: [], total: 0 }
  })
  const request = h.shop.showProduct({ id: 1 })
  await new Promise((resolve) => setImmediate(resolve))
  assert.equal(h.shop.page.value, 'detail')
  assert.equal(h.shop.busy.value, false)
  result.resolve(true)
  await request
})

test('a confirmed cancellation stays cancelled when the detail refresh fails', async () => {
  const h = setup(
    async (url) => {
      if (url.startsWith('/trade/order/cancel')) return true
      throw new Error('详情暂不可用')
    },
    async () => true
  )
  h.shop.page.value = 'order'
  h.shop.order.value = { id: 10, no: 'ORDER-10', status: 0, payStatus: false }
  await h.shop.cancelOrder()
  assert.equal(h.pending.filter((call) => call.method === 'DELETE').length, 1)
  assert.equal(h.shop.order.value.status, 40)
  assert.equal(h.shop.orderError.value, '详情暂不可用')
  await h.shop.cancelOrder()
  assert.equal(h.pending.filter((call) => call.method === 'DELETE').length, 1)
})

test('a paid order cannot enter the unpaid cancellation flow', async () => {
  const h = setup(
    async () => true,
    async () => true
  )
  h.shop.page.value = 'order'
  h.shop.order.value = { id: 10, status: 0, payStatus: true }
  await h.shop.cancelOrder()
  assert.equal(h.modals.length, 0)
  assert.equal(h.pending.length, 0)
})

test('late unauthorized responses cannot reopen login or erase a newer member', async () => {
  for (const newerMember of [false, true]) {
    const result = deferred()
    const h = setup(async (url) =>
      url === '/trade/order/get-detail' ? result.promise : { list: [], total: 0 }
    )
    h.shop.page.value = 'orders'
    const request = h.shop.showOrder({ id: 10 })
    if (newerMember) h.session.accessToken = 'member-b'
    else await h.shop.navigate('home')
    result.reject(Object.assign(new Error('expired'), { code: 401 }))
    await request
    assert.notEqual(h.shop.page.value, 'login')
    assert.equal(h.session.accessToken, newerMember ? 'member-b' : 'member-a')
  }
})

test('an old order filter failure cannot poison the newer successful filter', async () => {
  const result = deferred()
  const h = setup(async (url, data) =>
    data.status === 0 ? result.promise : { list: [{ id: 40, status: 40 }], total: 1 }
  )
  h.shop.page.value = 'orders'
  const first = h.shop.filterOrders(0)
  await h.shop.filterOrders(40)
  result.reject(new Error('旧筛选失败'))
  await first
  assert.equal(h.shop.orders.value[0].status, 40)
  assert.equal(h.shop.ordersError.value, '')
})

test('failed order pagination keeps earlier rows and retries the same page', async () => {
  let fail = true
  const h = setup(async (url, data) => {
    if (data.pageNo === 2 && fail) throw new Error('第二页暂不可用')
    return { list: [{ id: data.pageNo }], total: 3 }
  })
  h.shop.page.value = 'orders'
  await h.shop.loadOrders()
  await h.shop.loadOrders(true)
  assert.equal(h.shop.orders.value.length, 1)
  assert.equal(h.shop.ordersAppendFailed.value, true)
  fail = false
  await h.shop.loadOrders(true)
  assert.deepEqual(
    h.pending.map((call) => call.data.pageNo),
    [1, 2, 2]
  )
  assert.equal(h.shop.orders.value.length, 2)
  assert.equal(h.shop.ordersError.value, '')
})

test('uncertain order creation cannot be requoted or submitted twice in the same checkout', async () => {
  for (const outcome of ['network', 'server', 'malformed']) {
    const h = setup(async (url) => {
      if (url.endsWith('/pick-up-store/list')) return [{ id: 1 }, { id: 2 }]
      if (url === '/member/user/get') return { nickname: '会员', mobile: '13900000000' }
      if (url === '/trade/order/settlement')
        return { items: [{ skuId: 11 }], price: { payPrice: 100 } }
      if (url === '/trade/order/create') {
        if (outcome === 'malformed') return {}
        throw Object.assign(
          new Error('提交失败'),
          outcome === 'server' ? { code: 500, uncertain: true } : {}
        )
      }
      return {}
    })
    h.shop.page.value = 'detail'
    h.shop.selectedSku.value = { id: 11, stock: 3 }
    await h.shop.checkout(true)
    await h.shop.submitOrder()
    assert.equal(h.shop.submissionUncertain.value, true, outcome)
    await h.shop.refreshQuote()
    await h.shop.changeStore(2)
    await h.shop.submitOrder()
    assert.equal(h.shop.canSubmit.value, false)
    assert.equal(h.pending.filter((call) => call.url === '/trade/order/create').length, 1)
    assert.equal(h.pending.filter((call) => call.url === '/trade/order/settlement').length, 1)
  }
})

test('known business rejection permits explicit requote and retry', async () => {
  const h = setup(async (url) => {
    if (url.endsWith('/pick-up-store/list')) return [{ id: 1 }]
    if (url === '/member/user/get') return { nickname: '会员', mobile: '13900000000' }
    if (url === '/trade/order/settlement')
      return { items: [{ skuId: 11 }], price: { payPrice: 100 } }
    if (url === '/trade/order/create')
      throw Object.assign(new Error('库存不足'), { code: 1011004004 })
    return {}
  })
  h.shop.page.value = 'detail'
  h.shop.selectedSku.value = { id: 11, stock: 3 }
  await h.shop.checkout(true)
  await h.shop.submitOrder()
  assert.equal(h.shop.submissionUncertain.value, false)
  assert.equal(h.shop.canSubmit.value, false)
  await h.shop.refreshQuote()
  assert.equal(h.shop.canSubmit.value, true)
})

test('newly created order can refresh its status without a cart preload holding the lock', async () => {
  const cart = deferred(),
    started = deferred()
  const h = setup(async (url) => {
    if (url.endsWith('/pick-up-store/list')) return [{ id: 1 }]
    if (url === '/member/user/get') return { nickname: '会员', mobile: '13900000000' }
    if (url === '/trade/order/settlement')
      return { items: [{ skuId: 11 }], price: { payPrice: 100 } }
    if (url === '/trade/order/create') return { id: 77 }
    if (url === '/trade/order/get-detail') return { id: 77, status: 0 }
    if (url === '/trade/cart/list') {
      started.resolve()
      return cart.promise
    }
    return {}
  })
  h.shop.page.value = 'detail'
  h.shop.selectedSku.value = { id: 11, stock: 3 }
  await h.shop.checkout(true)
  const request = h.shop.submitOrder()
  await started.promise
  assert.equal(h.shop.busy.value, false)
  await h.shop.retryOrder()
  assert.equal(
    h.pending.filter((call) => call.url === '/trade/order/get-detail' && call.data.id === 77)
      .length,
    2
  )
  cart.resolve({ validList: [], invalidList: [] })
  await request
})
