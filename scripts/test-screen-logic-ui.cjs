// Isolated browser regression. Only fresh QA instances are saved and archived.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const origin = process.env.SCREEN_REVIEW_ORIGIN || 'http://127.0.0.1:5183'
const target = process.env.SCREEN_REVIEW_TARGET || 'saas'
const tenant = target === 'standalone' ? 10001 : 1
const prefix = target === 'standalone' ? '' : '/t/1'
const folder = path.resolve('.runtime/screen-logic-review')
const base = '/work/screen-instances'
const definitions = [
  { product: 'telecom-v1', name: '客响', screen: 'telecom', metric: 'oltDevices', field: 'metric-oltDevices', kpi: 'kpi-olt', json: '独立数据 JSON', jsonTab: '高级 JSON', formTab: '业务指标' },
  { product: 'fire-v1', name: '消防', screen: 'fire', metric: 'sensors', field: 'safety-metric-sensors', kpi: 'fire-kpi-sensors' },
  { product: 'geology-v1', name: '地灾', screen: 'geology', metric: 'onlineDevices', field: 'safety-metric-onlineDevices', kpi: 'geology-kpi-onlineDevices' },
  { product: 'government-v1', name: '政府', screen: 'government', metric: 'todayCases', field: 'safety-metric-todayCases', kpi: 'government-kpi-todayCases' }
]
const suite = process.env.SCREEN_REVIEW_SUITE || 'all'
const checks = [], errors = [], created = [], unrelatedCalls = []
let api, browser, context, page
const pass = (label, condition = true) => { assert.ok(condition, label); checks.push(label); console.log('PASS', label) }
const dialog = () => page.getByRole('dialog').filter({ has: page.getByRole('button', { name: '保存独立数据', exact: true }) })
const manage = spec => origin + prefix + '/screen/instances?product=' + spec.product
const display = (spec, id) => origin + prefix + '/report/' + spec.screen + '-screen?instance=' + id
const row = id => page.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: id })
async function tick() { await page.clock.fastForward(61000); await page.waitForTimeout(300) }
async function waitKpi(spec, text) { await page.waitForFunction(({ id, text }) => document.querySelector('[data-testid="' + id + '"]')?.textContent.includes(text), { id: spec.kpi, text }) }
async function gotoScreen(spec, id, text = '247') {
  await page.goto(display(spec, id), { timeout: 60000 })
  await waitKpi(spec, text)
  if (spec.screen === 'geology') await page.waitForSelector('[data-scene-ready=true]')
}
async function editorFor(spec, id) {
  await page.goto(manage(spec), { timeout: 60000 })
  const instanceRow = row(id)
  await instanceRow.getByRole('button', { name: '预览', exact: true }).click()
  await page.waitForURL(url => url.pathname.endsWith('/report/' + spec.screen + '-screen'))
  await waitKpi(spec, '247')
  pass(spec.name + ': the management preview opens the matching product and instance')
  await page.getByRole('button', { name: '大屏管理', exact: true }).click({ force: true })
  await row(id).getByRole('button', { name: '维护数据', exact: true }).click()
  await dialog().waitFor()
  return dialog()
}
async function checkEditors(spec) {
  await page.goto(manage(spec), { timeout: 60000 })
  await page.getByRole('button', { name: '创建独立大屏', exact: true }).click()
  const edit = dialog()
  await edit.waitFor()
  await edit.getByRole('textbox', { name: '实例名称', exact: true }).fill('QA 大屏逻辑 ' + spec.product + ' ' + Date.now())
  await edit.getByTestId(spec.field).locator('input').fill('246')
  await edit.getByRole('tab', { name: spec.jsonTab || 'JSON导入导出', exact: true }).click()
  const json = edit.getByRole('textbox', { name: spec.json || '大屏JSON数据', exact: true })
  const payload = JSON.parse(await json.inputValue())
  assert.equal(payload.metrics[spec.metric], 246)
  payload.metrics[spec.metric] = 247
  await json.fill(JSON.stringify(payload))
  await edit.getByRole('tab', { name: spec.formTab || '统计指标', exact: true }).click()
  assert.equal(await edit.getByTestId(spec.field).locator('input').inputValue(), '247')
  pass(spec.name + ': JSON edits survive switching to the form')
  await edit.getByRole('tab', { name: spec.jsonTab || 'JSON导入导出', exact: true }).click()
  await json.fill('{invalid')
  await edit.getByRole('tab', { name: spec.formTab || '统计指标', exact: true }).click()
  assert.equal(await edit.getByRole('tab', { name: spec.jsonTab || 'JSON导入导出', exact: true }).getAttribute('aria-selected'), 'true')
  assert.equal(await json.inputValue(), '{invalid')
  pass(spec.name + ': invalid JSON blocks tab switching without losing the draft')
  await json.fill(JSON.stringify(payload))
  await edit.getByRole('tab', { name: spec.formTab || '统计指标', exact: true }).click()
  const response = page.waitForResponse(r => r.request().method() === 'POST' && new URL(r.url()).pathname === '/admin-api' + base)
  await edit.getByRole('button', { name: '保存独立数据', exact: true }).click()
  const result = await (await response).json()
  assert.equal(result.code, 0, result.msg)
  created.push(result.data.id)
  assert.equal(result.data.payload.metrics[spec.metric], 247)
  assert.equal(result.data.lifecycle, 'draft')
  assert.equal(result.data.dataKind, 'customer')
  pass(spec.name + ': fresh customer instance saves the synchronized JSON value as a private draft')
  const id = result.data.id
  await row(id).waitFor()
  await row(id).getByRole('button', { name: '维护数据', exact: true }).click()
  await edit.waitFor()
  const current = (await api(base + '/' + id)).data
  const updated = structuredClone(current.payload)
  updated.metrics[spec.metric] = 248
  const concurrent = await api(base + '/' + id, { name: current.name, dataKind: current.dataKind, payload: updated, revision: current.revision }, 'PUT')
  assert.equal(concurrent.code, 0)
  await tick()
  assert.equal(await edit.getByTestId(spec.field).locator('input').inputValue(), '247')
  await edit.getByTestId(spec.field).locator('input').fill('249')
  const conflict = page.waitForResponse(r => r.request().method() === 'PUT' && new URL(r.url()).pathname === '/admin-api' + base + '/' + id)
  await edit.getByRole('button', { name: '保存独立数据', exact: true }).click()
  assert.equal((await (await conflict).json()).code, 409)
  assert.equal(await edit.getByTestId(spec.field).locator('input').inputValue(), '249')
  assert.equal((await api(base + '/' + id)).data.payload.metrics[spec.metric], 248)
  pass(spec.name + ': access refresh preserves the editing revision; conflicting saves retain the draft')
  await edit.getByRole('button', { name: '关闭', exact: true }).click()
  const fresh = (await api(base + '/' + id)).data
  fresh.payload.metrics[spec.metric] = 247
  assert.equal((await api(base + '/' + id, { name: fresh.name, dataKind: fresh.dataKind, payload: fresh.payload, revision: fresh.revision }, 'PUT')).code, 0)
  await editorFor(spec, id)
  await page.route('**/admin-api' + base + '/' + id, route => route.fulfill({ json: { code: 1002015002, msg: 'QA tenant expired', data: null } }))
  await tick()
  await edit.waitFor({ state: 'hidden' })
  pass(spec.name + ': an open editor clears its draft on tenant-expiry business errors')
  await page.unroute('**/admin-api' + base + '/' + id)
  return id
}
async function checkDisplay(spec, id, demo) {
  const current = (await api(base + '/' + id)).data
  const payload = structuredClone(demo)
  payload.metrics[spec.metric] = 247
  if (spec.screen === 'fire') payload.metrics.safetyDelta = -2.5
  if (spec.screen === 'geology') for (const r of payload.charts.alertToday) r.value = 0
  assert.equal((await api(base + '/' + id, { name: current.name, dataKind: 'demo', payload, revision: current.revision }, 'PUT')).code, 0)
  await gotoScreen(spec, id)
  pass(spec.name + ': the screen reads the saved independent instance')
  if (spec.screen === 'fire') pass('消防: falling safety score shows a negative change and down arrow', (await page.locator('.risk-change').innerText()).includes('↓ -2.5'))
  if (spec.screen === 'geology') pass('地灾: zero warning count displays 0 instead of unknown', (await page.locator('.geo-alert-ring strong').innerText()) === '0')
  if (spec.screen === 'telecom') {
    await page.getByRole('button', { name: '查看长武区域', exact: true }).click()
    pass('客响: map selection opens the selected area', (await page.locator('.screen-toast').innerText()).includes('长武'))
    await page.locator('.screen-toast').getByRole('button', { name: '关闭', exact: true }).click()
    await page.getByRole('button', { name: '放大业务地图', exact: true }).click({ force: true })
    await page.getByRole('button', { name: '复位业务地图', exact: true }).click({ force: true })
  } else if (spec.screen === 'government') {
    await page.getByTestId('government-point-qindu').click()
    await page.getByRole('dialog', { name: '秦都区', exact: true }).waitFor()
    await page.getByRole('button', { name: '关闭详情', exact: true }).click()
    await page.getByRole('navigation', { name: '城市数据专题' }).getByRole('button', { name: '民生服务', exact: true }).click()
    pass('政府: topic navigation filters the actual city points', await page.locator('.district-label.district').count() === 0 && await page.locator('.district-label.service').count() === 1)
    await page.getByRole('navigation', { name: '城市数据专题' }).getByRole('button', { name: '咸阳市总览', exact: true }).click()
  } else {
    const point = page.locator('[data-point-id="' + (spec.screen === 'fire' ? 'fire-center' : 'monitor-1') + '"]')
    const bounds = await point.boundingBox()
    assert.ok(bounds)
    await page.mouse.click(bounds.x + bounds.width / 2, bounds.y + bounds.height / 2)
    await page.getByRole('button', { name: '关闭详情', exact: true }).click()
    if (spec.screen === 'fire') {
      await page.locator('.fire-bottom-nav').getByRole('button', { name: '风险预警', exact: true }).click()
      pass('消防: risk view filters normal points', await page.locator('[data-point-id=normal-west]').count() === 0)
      await page.locator('.fire-bottom-nav').getByRole('button', { name: '综合态势', exact: true }).click()
    } else {
      await page.getByRole('checkbox', { name: '热力分布', exact: true }).uncheck()
      pass('地灾: the heat layer can be hidden', await page.locator('[data-layer=heat]').count() === 0)
      await page.getByRole('checkbox', { name: '热力分布', exact: true }).check()
      await page.locator('.geo-deformation').getByRole('button', { name: '倾角', exact: true }).click()
      pass('地灾: monitoring tabs select the requested series', (await page.locator('.geo-deformation .chart-unit').innerText()).includes('倾角'))
      await page.locator('.geo-deformation').getByRole('button', { name: '位移', exact: true }).click()
    }
  }
  for (const size of [{ width: 1366, height: 768 }, { width: 1920, height: 1080 }]) {
    await page.setViewportSize(size)
    await page.waitForTimeout(100)
    const bounds = await page.locator(spec.screen === 'telecom' ? '.telecom-stage' : '.safety-stage').boundingBox()
    assert.ok(bounds.x >= -1 && bounds.y >= -1 && bounds.x + bounds.width <= size.width + 1 && bounds.y + bounds.height <= size.height + 1)
  }
  await page.setViewportSize({ width: 1672, height: 941 })
  pass(spec.name + ': both 1366 and 1920 layouts keep the full canvas visible')
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.waitForFunction(selector => document.querySelector(selector), spec.screen === 'telecom' ? '.telecom-viewport.motion-paused' : '.safety-viewport.motion-stopped')
  pass(spec.name + ': the system reduced-motion setting pauses effects')
  await page.emulateMedia({ reducedMotion: 'no-preference' })
  await page.screenshot({ path: path.join(folder, target + '-' + spec.screen + '-review.png') })
  const interception = '**/admin-api' + base + '/' + id
  await page.route(interception, route => route.fulfill({ json: { code: 500, msg: 'QA transient outage', data: null } }))
  await tick()
  await waitKpi(spec, '247')
  await page.waitForFunction(selector => document.querySelector(selector)?.textContent.includes('保留'), spec.screen === 'telecom' ? '.source-badge' : '.safety-data-badge')
  pass(spec.name + ': transient server errors retain this instance with a stale-data message')
  await page.unroute(interception)
  await page.route(interception, route => route.fulfill({ json: { code: 1002015002, msg: 'QA tenant expired', data: null } }))
  await tick()
  await waitKpi(spec, '--')
  pass(spec.name + ': tenant-expiry business codes clear displayed private metrics')
  await page.unroute(interception)
  await tick()
  await waitKpi(spec, '247')
  pass(spec.name + ': restored access reloads the selected instance')
  if (spec.screen !== 'telecom') {
    await page.getByRole('button', { name: '动效设置', exact: true }).click({ force: true })
    const settings = page.getByRole('dialog', { name: '动效设置', exact: true })
    await settings.getByRole('checkbox', { name: '背景粒子', exact: true }).uncheck()
    await settings.getByRole('button', { name: '保存效果', exact: true }).click()
    await page.goto(origin + prefix + '/report/' + spec.screen + '-screen')
    await page.waitForFunction(() => document.querySelector('.safety-data-badge')?.textContent.includes('尚未保存'))
    pass(spec.name + ': switching to an unsaved preview resets instance-specific effects', await page.locator('.safety-particles').count() === 1)
    await gotoScreen(spec, id)
    pass(spec.name + ': returning to the instance restores only its own effect settings', await page.locator('.safety-particles').count() === 0)
    await page.getByRole('button', { name: '动效设置', exact: true }).click({ force: true })
    await settings.getByRole('checkbox', { name: '背景粒子', exact: true }).check()
    await settings.getByRole('button', { name: '保存效果', exact: true }).click()
    let started, release
    const begun = new Promise(resolve => { started = resolve })
    const held = new Promise(resolve => { release = resolve })
    const snapshot = (await api(base + '/' + id)).data
    let first = true
    await page.route(interception, async route => {
      if (first) { first = false; started(); await held; await route.fulfill({ json: { code: 0, data: snapshot } }).catch(() => {}); return }
      await route.fulfill({ json: { code: 1002015001, msg: 'QA tenant disabled', data: null } })
    })
    await page.getByRole('button', { name: '数据配置', exact: true }).click({ force: true })
    await begun
    await tick()
    await waitKpi(spec, '--')
    release()
    await page.waitForTimeout(300)
    pass(spec.name + ': a late editor response cannot reopen revoked data', await dialog().count() === 0)
    await page.unroute(interception)
  } else {
    await page.getByRole('button', { name: '数据配置', exact: true }).click({ force: true })
    const textarea = page.getByRole('textbox', { name: '独立大屏 JSON 数据', exact: true })
    const draft = JSON.parse(await textarea.inputValue())
    draft.metrics.oltDevices = 555
    await textarea.fill(JSON.stringify(draft))
    const downloadEvent = page.waitForEvent('download')
    await page.getByRole('button', { name: '导出数据', exact: true }).click()
    const download = await downloadEvent, file = path.join(folder, target + '-draft-export.json')
    await download.saveAs(file)
    assert.equal(JSON.parse(fs.readFileSync(file, 'utf8')).metrics.oltDevices, 555)
    pass('客响: export preserves the unsaved editing draft')
    await page.getByRole('button', { name: '应用预览', exact: true }).click()
    await waitKpi(spec, '555')
    pass('客响: a local preview is visibly marked as unsaved', (await page.locator('.source-badge').innerText()).includes('尚未保存'))
    await page.getByRole('button', { name: '关闭配置', exact: true }).click()
  }
  await page.goto(display(spec, id) + '&instance=')
  if (spec.screen === 'telecom') await page.waitForSelector('.source-badge.has-error')
  else await page.waitForSelector('.safety-data-badge.error')
  await waitKpi(spec, '--')
  pass(spec.name + ': malformed duplicate instance parameters never fall back to demo data')
}
async function lifecycle(spec, id) {
  await page.goto(manage(spec))
  await row(id).getByRole('button', { name: '成员授权', exact: true }).click()
  const members = page.getByRole('dialog', { name: '实例成员授权', exact: true })
  await members.waitFor()
  await page.route('**/admin-api' + base + '/products', route => route.fulfill({ json: { code: 1002015002, msg: 'QA expired membership', data: null } }))
  await tick()
  await members.waitFor({ state: 'hidden' })
  pass(spec.name + ': permission loss closes the member authorization dialog')
  await page.unroute('**/admin-api' + base + '/products')
  await page.goto(manage(spec))
  await row(id).getByRole('button', { name: '成员授权', exact: true }).click()
  await members.waitFor()
  const memberResponse = page.waitForResponse(r => r.request().method() === 'PUT' && new URL(r.url()).pathname.endsWith('/' + id + '/members'))
  await members.getByRole('button', { name: '保存成员授权', exact: true }).click()
  assert.equal((await (await memberResponse).json()).code, 0)
  pass(spec.name + ': empty explicit membership saves without making the instance public')
  for (const [button, state] of [['发布', 'published'], ['撤回', 'draft'], ['归档', 'archived']]) {
    await row(id).getByRole('button', { name: button, exact: true }).click()
    const done = page.waitForResponse(r => r.request().method() === 'PUT' && new URL(r.url()).pathname.endsWith('/' + id + '/lifecycle'))
    await page.getByRole('button', { name: '确定', exact: true }).click()
    const result = await (await done).json()
    assert.equal(result.code, 0, result.msg)
    assert.equal(result.data.lifecycle, state)
    await page.waitForTimeout(200)
  }
  await page.locator('.list-toolbar .el-switch').click()
  assert.equal(await page.getByRole('switch', { name: '归档实例' }).getAttribute('aria-checked'), 'true')
  await row(id).getByRole('button', { name: '恢复', exact: true }).click()
  const restored = page.waitForResponse(r => r.request().method() === 'PUT' && new URL(r.url()).pathname.endsWith('/' + id + '/lifecycle'))
  await page.getByRole('button', { name: '确定', exact: true }).click()
  assert.equal((await (await restored).json()).data.lifecycle, 'draft')
  pass(spec.name + ': publish, withdraw, archive and restore persist; restore returns to draft')
}
async function main() {
  fs.mkdirSync(folder, { recursive: true })
  const { createTelecomDemo } = await import('../extensions/screen-kit/telecom-data.mjs')
  const { createSafetyDemo } = await import('../extensions/screen-kit/safety-data.mjs')
  const stored = JSON.parse(fs.readFileSync(target === 'standalone' ? '.runtime/standalone/acceptance-account.json' : '.runtime/demo-accounts.json', 'utf8'))
  const account = target === 'standalone' ? stored : stored.admin
  browser = await chromium.launch({ channel: 'msedge', headless: true })
  context = await browser.newContext({ viewport: { width: 1672, height: 941 } })
  page = await context.newPage()
  page.setDefaultTimeout(30000)
  page.on('pageerror', error => errors.push(error.message))
  const auth = await (await context.request.post(origin + '/admin-api/system/auth/login', { headers: { 'tenant-id': String(tenant) }, data: { username: account.username, password: account.password } })).json()
  assert.equal(auth.code, 0, auth.msg)
  api = async (url, data, method = 'GET') => (await context.request.fetch(origin + '/admin-api' + url, { method, data, headers: { 'tenant-id': String(tenant), Authorization: 'Bearer ' + auth.data.accessToken } })).json()
  await page.goto(origin + prefix + '/login', { timeout: 60000 })
  await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
  await page.locator('input[type=password]:visible').fill(account.password)
  await page.getByRole('button', { name: '登录', exact: true }).click()
  await page.waitForURL(url => !url.pathname.endsWith('/login'), { timeout: 60000 })
  await page.clock.install()
  page.on('request', request => { const p = new URL(request.url()).pathname; if (/^\/admin-api\/(?:work\/dashboard|crm\/|erp\/|iot\/|bpm\/)/.test(p)) unrelatedCalls.push(p) })
  for (const spec of definitions.filter(s => suite === 'all' || s.screen === suite)) {
    const id = await checkEditors(spec)
    await checkDisplay(spec, id, spec.screen === 'telecom' ? createTelecomDemo() : createSafetyDemo(spec.product))
    await lifecycle(spec, id)
  }
  pass('No unrelated CRM, ERP, IoT or BPM business data was requested', unrelatedCalls.length === 0)
  pass('No browser JavaScript exceptions', errors.length === 0)
}
main().catch(async error => {
  console.error(error.stack)
  if (page) await page.screenshot({ path: path.join(folder, target + '-failure.png') }).catch(() => {})
  process.exitCode = 1
}).finally(async () => {
  const cleanupErrors = []
  if (api) for (const id of created) {
    try {
      const current = (await api(base + '/' + id)).data
      if (current.lifecycle !== 'archived') assert.equal((await api(base + '/' + id + '/lifecycle', { revision: current.revision, lifecycle: 'archived' }, 'PUT')).code, 0)
    } catch { cleanupErrors.push(id) }
  }
  fs.writeFileSync(path.join(folder, target + '-' + suite + '-ui.json'), JSON.stringify({ origin, target, checks, errors, unrelatedCalls, qaInstances: created, cleanupErrors, success: !process.exitCode && cleanupErrors.length === 0 }, null, 2))
  if (cleanupErrors.length) process.exitCode = 1
  await browser?.close()
})
