// Run the actual axios interceptor with an isolated adapter; no live credentials or writes.
const { test } = require('node:test')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const ts = require('../app/yudao-ui-admin-vue3/node_modules/typescript')
const axiosModule = require('../app/yudao-ui-admin-vue3/node_modules/axios/dist/node/axios.cjs')

function harness(options = {}) {
  let tokens = { accessToken: 'old-access', refreshToken: options.noRefresh ? undefined : 'old-refresh' }
  const calls = [], confirmations = [], navigations = []
  const raw = axiosModule.create(), publicAxios = axiosModule.create()
  const adapter = async config => {
    calls.push({ url: config.url, authorization: config.headers?.Authorization, tenant: config.headers?.['tenant-id'], visit: config.headers?.['visit-tenant-id'] })
    if (calls.length > 12) throw Error('Unexpected repeated request loop')
    const refresh = config.url.includes('/system/auth/refresh-token')
    const data = refresh ? await options.refresh?.(config) : await options.request?.(config)
    return { data: data || { code: 401, msg: 'expired' }, status: 200, statusText: 'OK', headers: {}, config, request: { responseType: config.responseType } }
  }
  raw.defaults.adapter = adapter; publicAxios.defaults.adapter = adapter
  publicAxios.create = () => raw
  const mocks = {
    axios: publicAxios,
    'element-plus': { ElMessage: { error() {} }, ElNotification: { error() {} }, ElMessageBox: { confirm(...args) { confirmations.push(args); return new Promise(() => {}) } } },
    qs: require('../app/yudao-ui-admin-vue3/node_modules/qs'),
    '@/config/axios/config': { config: { result_code: 200, base_url: 'http://fixture/admin-api', request_timeout: 500 } },
    '@/utils/auth': { getAccessToken: () => tokens.accessToken, getRefreshToken: () => tokens.refreshToken, getTenantId: () => 163, getVisitTenantId: () => options.visitTenant,
      setToken(value) { tokens = { ...value } }, removeToken() { tokens = {} } },
    './errorCode': { 401: 'expired', default: 'failed' }, '@/router': { resetRouter() {} },
    '@/hooks/web/useCache': { deleteUserCache() {} }, '@/utils/encrypt': { ApiEncrypt: { getEncryptHeader: () => 'encrypted' } },
    '@/tenant/session': { tenantSession: { loginUrl: () => 'http://fixture/t/163/login' } }
  }
  const code = fs.readFileSync('app/yudao-ui-admin-vue3/src/config/axios/service.ts', 'utf8')
    .replaceAll('import.meta.env.VITE_APP_TENANT_ENABLE', '"true"')
  const js = ts.transpileModule(code, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: true } }).outputText
  const exports = {}
  vm.runInNewContext(js, { exports, require(name) { if (!(name in mocks)) throw Error('Unexpected import ' + name); return mocks[name] },
    useI18n: () => ({ t: key => key }), console: { log() {}, error() {} }, URL, Response, setTimeout, clearTimeout,
    window: { location: { href: 'http://fixture/t/163/crm/customer', pathname: '/t/163/crm/customer', assign(url) { navigations.push(url) } } } })
  return { service: exports.service, calls, confirmations, navigations, tokens: () => tokens, changeTokens(value) { tokens = value } }
}
async function settled(promise) {
  let timer
  try { return await Promise.race([promise.then(value => ({ status: 'fulfilled', value }), reason => ({ status: 'rejected', reason })),
    new Promise(resolve => { timer = setTimeout(() => resolve({ status: 'pending' }), 400) })]) }
  finally { clearTimeout(timer) }
}
const delay = ms => new Promise(resolve => setTimeout(resolve, ms))

test('missing refresh token never leaves later requests pending', async () => {
  const h = harness({ noRefresh: true })
  assert.equal((await settled(h.service.get('/crm/customer/page'))).status, 'rejected')
  assert.equal((await settled(h.service.get('/crm/contact/page'))).status, 'rejected')
  assert.equal(h.confirmations.length, 1)
})
test('failed refresh settles the entire concurrent queue without replaying old credentials', async () => {
  const h = harness({ refresh: async () => { await delay(30); return { code: 400, msg: '无效的刷新令牌' } } })
  const results = await Promise.all([settled(h.service.get('/crm/customer/page')), settled(h.service.get('/crm/contact/page'))])
  assert.ok(results.every(r => r.status === 'rejected'), JSON.stringify(results.map(r => r.status)))
  assert.equal(h.calls.filter(c => c.url.includes('/refresh-token')).length, 1)
  assert.equal(h.calls.filter(c => !c.url.includes('/refresh-token')).length, 2)
})
test('successful refresh is shared and preserves the requested tenant', async () => {
  const h = harness({ refresh: async () => { await delay(30); return { code: 0, data: { accessToken: 'new-access', refreshToken: 'new-refresh' } } },
    request: config => config.headers.Authorization === 'Bearer new-access' ? { code: 0, data: { ok: true } } : { code: 401 } })
  const results = await Promise.all([settled(h.service.get('/crm/customer/page')), settled(h.service.get('/crm/contact/page'))])
  assert.ok(results.every(r => r.status === 'fulfilled'))
  assert.equal(h.calls.filter(c => c.url.includes('/refresh-token')).length, 1)
  assert.ok(h.calls.every(c => c.tenant === '163' || c.tenant === 163))
})
test('second 401 after refresh rejects instead of waiting on its own refresh queue', async () => {
  const h = harness({ refresh: async () => ({ code: 0, data: { accessToken: 'new-access', refreshToken: 'new-refresh' } }) })
  assert.equal((await settled(h.service.get('/crm/customer/page'))).status, 'rejected')
  assert.equal(h.calls.filter(c => c.url.includes('/refresh-token')).length, 1)
})
test('a stale refresh must not resurrect a signed-out or replaced session', async () => {
  let release
  const h = harness({ refresh: async () => { await new Promise(resolve => { release = resolve }); return { code: 0, data: { accessToken: 'stale-access', refreshToken: 'stale-refresh' } } } })
  const request = settled(h.service.get('/crm/customer/page'))
  while (!release) await delay(2)
  h.changeTokens({ accessToken: 'other-account', refreshToken: 'other-refresh' }); release()
  assert.equal((await request).status, 'rejected')
  assert.deepEqual(h.tokens(), { accessToken: 'other-account', refreshToken: 'other-refresh' })
})
test('public login errors are never retried with another refresh credential', async () => {
  const h = harness({ refresh: async () => ({ code: 0, data: { accessToken: 'unexpected', refreshToken: 'unexpected' } }) })
  assert.equal((await settled(h.service.post('/system/auth/login', { username: 'x', password: 'wrong' }))).status, 'rejected')
  assert.equal(h.calls.filter(c => c.url.includes('/refresh-token')).length, 0)
})
test('JSON document export keeps the original Blob including its media type', async () => {
  const file = new Blob(['{"company":"示例企业","amount":120}'], { type: 'application/json' })
  const h = harness({ request: () => file })
  const result = await h.service.get('/work/ocr/jobs/fixture/download/json', { responseType: 'blob' })
  assert.equal(result, file)
  assert.equal(JSON.parse(await result.text()).amount, 120)
})
test('JSON errors with a charset are rejected instead of downloaded as spreadsheets', async () => {
  const h = harness({ request: () => new Blob(['{"code":400,"msg":"表格结构不完整"}'], { type: 'application/json;charset=UTF-8' }) })
  assert.equal((await settled(h.service.get('/work/ocr/jobs/fixture/download/xlsx', { responseType: 'blob' }))).status, 'rejected')
})
test('permission-info refresh never inherits the currently visited enterprise', async () => {
  const h = harness({ visitTenant: 164, refresh: async () => ({ code: 0, data: { accessToken: 'new-access', refreshToken: 'new-refresh' } }),
    request: config => config.headers.Authorization === 'Bearer new-access' ? { code: 0, data: {} } : { code: 401 } })
  await h.service.get('/system/auth/get-permission-info', { headers: { isVisitTenant: false } })
  assert.ok(h.calls.every(call => !call.visit), JSON.stringify(h.calls.map(c => ({ url: c.url, visit: c.visit }))))
})
test('login-log endpoints carry authentication and are not mistaken for public login', async () => {
  const h = harness({ request: config => ({ code: 0, data: { sent: config.headers.Authorization } }) })
  const result = await h.service.get('/system/login-log/page')
  assert.equal(result.data.sent, 'Bearer old-access')
})
