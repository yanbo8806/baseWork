const { test } = require('node:test')
const assert = require('node:assert/strict'),
  fs = require('node:fs'),
  vm = require('node:vm')
const ts = require('../app/yudao-ui-admin-vue3/node_modules/typescript')
const vue = require('../app/yudao-mall-uniapp/node_modules/vue')
function harness(handler, cache = '{}') {
  const storage = new Map([['work.mall.164.session', cache]]),
    calls = []
  const source = ts.transpileModule(
    fs.readFileSync('app/yudao-mall-uniapp/work-src/api.js', 'utf8'),
    {
      compilerOptions: {
        module: ts.ModuleKind.CommonJS,
        target: ts.ScriptTarget.ES2022,
      },
    }
  ).outputText
  const exports = {}
  vm.runInNewContext(source, {
    exports,
    require: (name) =>
      name === 'vue'
        ? vue
        : {
            tenantId: () => '164',
            storageKey: () => 'work.mall.164.session',
            queryString: () => '',
          },
    location: { search: '?tenantId=164', origin: 'http://fixture' },
    sessionStorage: {
      getItem: (k) => storage.get(k),
      setItem: (k, v) => storage.set(k, v),
    },
    uni: {
      request: (options) => {
        calls.push(options.url)
        Promise.resolve()
          .then(() => handler(options))
          .then(
            (data) => options.success(data?.statusCode ? data : { data }),
            () => options.fail()
          )
      },
    },
  })
  return { ...exports, calls }
}
test('malformed member cache cannot crash session initialization', () => {
  for (const raw of ['null', '123', '[1]', 'bad']) {
    const h = harness(() => ({ code: 0 }), raw)
    h.saveSession({ accessToken: 'valid' })
    assert.equal(h.session.accessToken, 'valid')
  }
})
test('member refresh cannot restore credentials after logout', async () => {
  let release, signal
  const started = new Promise((resolve) => {
    signal = resolve
  })
  const h = harness(async (options) => {
    if (options.url.includes('/refresh-token')) {
      signal()
      await new Promise((resolve) => {
        release = resolve
      })
      return { code: 0, data: { accessToken: 'new', refreshToken: 'refresh' } }
    }
    return { code: 401, msg: 'expired' }
  }, JSON.stringify({ accessToken: 'old', refreshToken: 'refresh' }))
  const request = h.api('/trade/cart/list')
  await started
  h.saveSession({})
  release()
  await assert.rejects(request, /已变化/)
  assert.equal(h.session.accessToken, undefined)
})
test('member retry after a second 401 clears the unusable session', async () => {
  const h = harness(
    (options) =>
      options.url.includes('/refresh-token')
        ? { code: 0, data: { accessToken: 'new', refreshToken: 'refresh' } }
        : { code: 401, msg: 'expired' },
    JSON.stringify({ accessToken: 'old', refreshToken: 'refresh' })
  )
  await assert.rejects(h.api('/trade/cart/list'))
  assert.equal(h.calls.filter((url) => url.includes('/refresh-token')).length, 1)
  assert.equal(h.session.accessToken, undefined)
})

test('a concurrent request can complete after the same member rotates refresh tokens', async () => {
  let finishOld, started
  const ready = new Promise((resolve) => {
    started = resolve
  })
  const h = harness(async (options) => {
    if (options.url.includes('/refresh-token'))
      return { code: 0, data: { accessToken: 'new', refreshToken: 'rotated' } }
    if (options.header.Authorization === 'Bearer new') return { code: 0, data: 1 }
    if (options.url.endsWith('/slow')) {
      started()
      await new Promise((resolve) => {
        finishOld = resolve
      })
    }
    return { code: 401 }
  }, JSON.stringify({ accessToken: 'old', refreshToken: 'old-refresh' }))
  const context = h.memberContext(),
    slow = h.api('/slow')
  await ready
  await h.api('/fast')
  finishOld()
  assert.equal(await slow, 1)
  assert.equal(h.memberContext(), context)
})

test('a transient token-refresh failure preserves the member session for retry', async () => {
  let failed = true
  const h = harness((options) => {
    if (options.url.includes('/refresh-token')) {
      if (failed) throw new Error('offline')
      return {
        code: 0,
        data: { accessToken: 'new', refreshToken: 'new-refresh' },
      }
    }
    return options.header.Authorization === 'Bearer new' ? { code: 0, data: 1 } : { code: 401 }
  }, JSON.stringify({ accessToken: 'old', refreshToken: 'refresh' }))
  const context = h.memberContext()
  await assert.rejects(h.api('/trade/cart/list'), /网络连接失败/)
  assert.equal(h.session.accessToken, 'old')
  assert.equal(h.memberContext(), context)
  failed = false
  assert.equal(await h.api('/trade/cart/list'), 1)
})

test('a new member does not join the previous members pending refresh', async () => {
  let release, began
  const ready = new Promise((resolve) => {
    began = resolve
  })
  const h = harness(async (options) => {
    if (options.url.includes('refreshToken=refresh-a')) {
      began()
      await new Promise((resolve) => {
        release = resolve
      })
      return {
        code: 0,
        data: { accessToken: 'rotated-a', refreshToken: 'a2' },
      }
    }
    if (options.url.includes('refreshToken=refresh-b'))
      return {
        code: 0,
        data: { accessToken: 'rotated-b', refreshToken: 'b2' },
      }
    return options.header.Authorization === 'Bearer rotated-b'
      ? { code: 0, data: 'member-b' }
      : { code: 401 }
  }, JSON.stringify({ accessToken: 'member-a', refreshToken: 'refresh-a' }))
  const stale = h.api('/slow')
  const rejected = assert.rejects(stale, /已变化/)
  await ready
  h.saveSession({ accessToken: 'member-b', refreshToken: 'refresh-b' })
  const fresh = h.api('/fast')
  try {
    const pending = Promise.race([
      fresh,
      new Promise((resolve, reject) =>
        setTimeout(() => reject(new Error('new member joined stale refresh')), 1500)
      ),
    ])
    assert.equal(await pending, 'member-b')
  } finally {
    release()
  }
  await rejected
  assert.equal(h.session.accessToken, 'rotated-b')
})

test('HTTP unauthorized without an envelope refreshes the session', async () => {
  const h = harness((options) => {
    if (options.url.includes('/refresh-token'))
      return {
        code: 0,
        data: { accessToken: 'new', refreshToken: 'new-refresh' },
      }
    return options.header.Authorization === 'Bearer new'
      ? { code: 0, data: true }
      : { statusCode: 401, data: { message: 'unauthorized' } }
  }, JSON.stringify({ accessToken: 'old', refreshToken: 'refresh' }))
  assert.equal(await h.api('/trade/cart/list'), true)
  assert.equal(h.calls.filter((url) => url.includes('/refresh-token')).length, 1)
})

test('transport, server and malformed mutation responses are marked as uncertain', async () => {
  for (const response of [
    null,
    { statusCode: 503, data: { code: 0 } },
    { code: 500, msg: '服务异常' },
    'not-json',
  ]) {
    const h = harness(() => {
      if (response === null) throw new Error('offline')
      return response
    })
    await assert.rejects(h.api('/trade/order/create', {}, 'POST'), (e) => e.uncertain === true)
  }
  const known = harness(() => ({ code: 400, msg: '库存不足' }))
  await assert.rejects(
    known.api('/trade/order/create', {}, 'POST'),
    (e) => e.uncertain === false && e.code === 400
  )
})

test('an HTTP server error cannot trigger a mutation retry through a contradictory envelope', async () => {
  const h = harness(
    () => ({ statusCode: 503, data: { code: 401, msg: '服务故障' } }),
    JSON.stringify({ accessToken: 'member-a', refreshToken: 'refresh-a' })
  )
  await assert.rejects(
    h.api('/trade/order/create', {}, 'POST'),
    (e) => e.code === 503 && e.uncertain
  )
  assert.equal(h.calls.length, 1)
  assert.equal(h.session.accessToken, 'member-a')
})
