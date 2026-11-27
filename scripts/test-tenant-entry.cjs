const { test } = require('node:test')
const assert = require('node:assert/strict')
const fs = require('fs')
const ts = require('../app/yudao-ui-admin-vue3/node_modules/typescript')

const source = fs.readFileSync('extensions/tenant-session/index.ts', 'utf8')
const output = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText
const scope = { exports: {} }
new Function('exports', 'module', output)(scope.exports, scope)
const { TenantSession, scopedStorage, tenantId } = scope.exports
const storage = () => {
  const values = new Map()
  return { get length() { return values.size }, key: i => [...values.keys()][i] ?? null,
    getItem: k => values.get(k) ?? null, setItem: (k, v) => values.set(k, String(v)),
    removeItem: k => values.delete(k), clear: () => values.clear() }
}
const environment = (href, { domain = null, disabled = false, name = '青禾制造（演示租户）', mode = 'saas', fixedTenant = 163 } = {}) => {
  let current = new URL(href)
  const requests = []
  global.location = current
  global.history = { state: null, replaceState(_state, _title, url) { current = new URL(url, current); global.location = current } }
  global.fetch = async (url, options) => {
    requests.push({ url, options })
    const u = new URL(url, current)
    let data
    if (u.pathname.endsWith('/work/deployment')) data = { mode, tenantId: fixedTenant }
    else if (u.pathname.endsWith('get-id-by-name')) data = u.searchParams.get('name') === name ? 163 : null
    else if (u.pathname.endsWith('get-by-website')) data = domain
    else if (u.pathname.endsWith('/public')) {
      const id = Number(u.searchParams.get('tenantId'))
      const accepted = !disabled && [1, 162, 163].includes(id)
      data = { tenantId: accepted ? id : 1, tenantName: accepted ? (id === 1 ? 'Work演示企业' : name) : '', name: '当前品牌' }
    } else throw Error('Unexpected request ' + url)
    return { ok: true, json: async () => ({ code: 0, data }) }
  }
  return { requests, url: () => current }
}

test('storage adapters isolate enumeration, mutations and clear', () => {
  const raw=storage(), a=scopedStorage(raw,'a:'), b=scopedStorage(raw,'b:')
  raw.setItem('legacy','kept');a.setItem('token','A');b.setItem('token','B')
  assert.equal(a.getItem('token'),'A');assert.equal(b.getItem('token'),'B')
  assert.equal(a.length,1);assert.equal(a.key(0),'token');assert.equal(a.key(1),null)
  a.clear();assert.equal(b.getItem('token'),'B');assert.equal(raw.getItem('legacy'),'kept')
})
test('tenant IDs reject unsafe, ambiguous and malformed selectors', () => {
  for(const value of ['',0,-1,1.5,'0163','163x','../1',Number.MAX_SAFE_INTEGER+1]) assert.throws(()=>tenantId(value))
  assert.equal(tenantId('163'),163)
})
test('named link resolves before any authenticated request and preserves redirect', async () => {
  const env=environment('http://localhost/login?tenantName='+encodeURIComponent('青禾制造（演示租户）')+'&redirect=%2Fcrm%2Fcustomer')
  const session=new TenantSession('pc','/admin-api')
  const entry=await session.initialize()
  assert.equal(entry.id,163);assert.equal(env.url().pathname,'/t/163/login')
  assert.equal(env.url().searchParams.get('redirect'),'/crm/customer');assert.equal(env.url().searchParams.has('tenantName'),false)
  assert.ok(env.requests.every(r=>!r.options.headers?.Authorization&&r.options.credentials==='omit'))
})
test('tenant path wins over conflicting query and retains arbitrary business query', async () => {
  const env=environment('http://localhost/t/163/crm/customer?id=9&tenantName=Work')
  const session=new TenantSession('pc','/admin-api')
  await session.initialize()
  assert.equal(env.url().pathname,'/t/163/crm/customer');assert.equal(env.url().searchParams.get('id'),'9')
  assert.equal(session.loginUrl(),'http://localhost/t/163/login')
})
test('bare tenant path canonicalizes without duplicating the tenant prefix', async () => {
  const env=environment('http://localhost/t/163')
  await new TenantSession('pc','/admin-api').initialize()
  assert.equal(env.url().pathname,'/t/163/')
})
test('bound host selects its tenant rather than an existing default login', async () => {
  const env=environment('http://qinghe.example/login',{domain:{id:163,name:'青禾'}})
  const session=new TenantSession('pc','/admin-api')
  await session.initialize()
  assert.equal(session.current.id,163);assert.equal(env.url().pathname,'/t/163/login')
})
test('unknown name and disabled tenant fail closed', async () => {
  environment('http://localhost/login?tenantName=missing')
  const unknown=new TenantSession('pc','/admin-api')
  await assert.rejects(()=>unknown.initialize());assert.throws(()=>unknown.current)
  environment('http://localhost/t/163/login',{disabled:true})
  const disabled=new TenantSession('pc','/admin-api')
  await assert.rejects(()=>disabled.initialize());assert.throws(()=>disabled.current)
})
test('subdirectory, mobile hash and cache scopes stay distinct', async () => {
  const env=environment('http://localhost/work/t/163/#/pages/index/index')
  const mobile=new TenantSession('h5','/admin-api/','/work/')
  await mobile.initialize()
  assert.equal(env.url().pathname,'/work/t/163/');assert.equal(env.url().hash,'#/pages/index/index')
  assert.equal(mobile.prefix,'work:v2:h5:tenant:163:')
})
test('standalone uses the same entry code without tenant selector or enterprise discovery', async () => {
  const env = environment('http://customer.example/login?redirect=%2Fscreen%2Finstances', { mode: 'standalone' })
  const session = new TenantSession('pc', '/admin-api')
  await session.initialize()
  assert.equal(session.standalone, true)
  assert.equal(session.current.id, 163)
  assert.equal(env.url().pathname, '/login')
  assert.equal(session.loginUrl(), 'http://customer.example/login')
  assert.equal(session.path('/screen/instances'), '/screen/instances')
  assert.ok(!env.requests.some(r => r.url.includes('/system/tenant/')))
  assert.throws(() => session.base(1))
})
test('standalone rejects foreign paths and selectors without loading their brand', async () => {
  for (const suffix of ['/t/1/login', '/login?tenantId=1', '/login?tenantName=other', '/login?visitTenantId=1']) {
    const env = environment('http://customer.example' + suffix, { mode: 'standalone' })
    await assert.rejects(() => new TenantSession('pc', '/admin-api').initialize())
    assert.ok(!env.requests.some(r => r.url.endsWith('tenantId=1')))
  }
})
test('standalone canonicalizes its legacy path and supports the shared mobile entry', async () => {
  const env = environment('http://customer.example/work/t/163/#/pages/index/index', { mode: 'standalone' })
  const session = new TenantSession('h5', '/admin-api', '/work/')
  await session.initialize()
  assert.equal(env.url().pathname, '/work/')
  assert.equal(env.url().hash, '#/pages/index/index')
  assert.equal(session.prefix, 'work:v2:h5:tenant:163:')
})
test('unknown deployment policy fails closed', async () => {
  environment('http://customer.example/login', { mode: 'future-unsupported' })
  await assert.rejects(() => new TenantSession('pc', '/admin-api').initialize())
})
