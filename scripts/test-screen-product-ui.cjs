const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')
const origin = 'http://localhost:8080', folder = '.runtime/telecom-screen'
const manifest = JSON.parse(fs.readFileSync(folder + '/product-test-accounts.json', 'utf8'))
const tenant = manifest.tenants[0], checks = [], errors = [], businessCalls = []
const record = (label, ok = true) => { assert.ok(ok, label); checks.push(label); console.log('PASS', label) }
async function login(page, account, id) {
  await page.goto(origin + '/t/' + id + '/login', { timeout: 60000 })
  const username = page.locator('input[placeholder*=账号]:visible, input[placeholder*=用户名]:visible').first()
  await username.waitFor(); await username.fill(account.username)
  await page.locator('input[type=password]:visible').fill(account.password)
  await page.getByRole('button', { name: '登录', exact: true }).click()
  await page.waitForURL(url => !url.pathname.endsWith('/login'), { timeout: 60000 })
}
function watch(page) {
  page.on('pageerror', error => errors.push(error.message))
  page.on('request', request => {
    const path = new URL(request.url()).pathname
    if (['/work/dashboard', '/work/native-iot', '/iot/', '/crm/', '/erp/', '/bpm/'].some(prefix => path.startsWith('/admin-api' + prefix))) businessCalls.push(path)
  })
}
async function client(context, account, id) {
  const auth = await (await context.request.post(origin + '/admin-api/system/auth/login', { headers: { 'tenant-id': String(id) }, data: { username: account.username, password: account.password } })).json()
  assert.equal(auth.code, 0)
  const headers = { 'tenant-id': String(id), Authorization: 'Bearer ' + auth.data.accessToken }
  return async (path, data, method = data ? 'PUT' : 'GET') => {
    const response = await context.request.fetch(origin + '/admin-api' + path, { method, headers, data })
    const result = await response.json(); assert.equal(result.code, 0, result.msg); return result.data
  }
}
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1560, height: 1000 } })
  const page = await context.newPage(); watch(page)
  let createdId
  try {
    await login(page, tenant, tenant.id)
    await page.goto(origin + '/t/' + tenant.id + '/screen/instances')
    await page.getByTestId('screen-management').waitFor()
    await page.getByRole('button', { name: '创建独立大屏', exact: true }).waitFor()
    record('Customer sidebar includes the independently entitled screen management module', await page.locator('.el-menu').getByText('独立客户大屏', { exact: true }).count() > 0)
    await page.getByRole('button', { name: '创建独立大屏', exact: true }).click()
    const dialog = page.getByRole('dialog').filter({ hasText: '创建独立大屏' })
    await dialog.waitFor()
    await dialog.getByRole('textbox', { name: '实例名称', exact: true }).fill('QA 浏览器独立大屏')
    const metric = dialog.getByTestId('metric-oltDevices').locator('input')
    record('New customer form starts without platform/demo business numbers', await metric.inputValue() === '')
    await metric.fill('246')
    await dialog.getByRole('tab', { name: '趋势与分布', exact: true }).click()
    await dialog.getByRole('button', { name: '添加趋势项', exact: true }).click()
    await dialog.getByRole('textbox', { name: '趋势日期', exact: true }).fill('11.07')
    await dialog.getByRole('spinbutton', { name: '趋势数值', exact: true }).fill('120')
    const creation = page.waitForResponse(response => response.request().method() === 'POST' && new URL(response.url()).pathname === '/admin-api/work/screen-instances')
    await dialog.getByRole('button', { name: '保存独立数据', exact: true }).click()
    const created = await (await creation).json(); assert.equal(created.code, 0, created.msg); createdId = created.data.id
    await dialog.waitFor({ state: 'hidden' })
    record('Form persists a new independent instance and chart series', created.data.payload.metrics.oltDevices === 246 && created.data.payload.qualityTrend[0].value === 120)
    const row = page.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: createdId })
    await row.getByRole('button', { name: '预览', exact: true }).click()
    await page.getByTestId('kpi-olt').waitFor()
    await page.waitForFunction(() => document.querySelector('[data-testid=kpi-olt]')?.textContent.includes('246'))
    record('Preview reads saved data and hides the reference demo logo for customer data', await page.locator('.screen-brand').count() === 0)
    await page.getByRole('button', { name: '大屏管理', exact: true }).click({ force: true })
    await page.getByTestId('screen-management').waitFor()
    await page.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: createdId }).getByRole('button', { name: '发布', exact: true }).click()
    await page.getByRole('button', { name: '确定', exact: true }).click()
    await page.waitForFunction(id => Array.from(document.querySelectorAll('.el-table__row')).some(row => row.textContent.includes(id) && row.textContent.includes('已发布')), createdId)
    record('Publishing is available from the normal management table')
    await page.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: createdId }).getByRole('button', { name: '归档', exact: true }).click()
    await page.getByRole('button', { name: '确定', exact: true }).click()
    await page.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: createdId }).waitFor({ state: 'hidden' })
    await page.locator('.list-toolbar .el-switch').click()
    await page.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: createdId }).getByRole('button', { name: '恢复', exact: true }).waitFor()
    record('Archiving retains a recoverable instance in the archive view')
    await page.locator('.list-toolbar .el-switch').click()
    await page.locator('.el-message').first().waitFor({ state: 'hidden', timeout: 10000 }).catch(() => {})
    await page.screenshot({ path: folder + '/qa/product-management.png', fullPage: true })

    const viewerContext = await browser.newContext({ viewport: { width: 1560, height: 1000 } })
    const viewer = await viewerContext.newPage(); watch(viewer)
    await login(viewer, tenant.users.viewer, tenant.id)
    await viewer.goto(origin + '/t/' + tenant.id + '/screen/instances')
    await viewer.getByTestId('screen-management').waitFor()
    await viewer.getByTestId('screen-instance-table').getByRole('row').filter({ hasText: manifest.instanceId }).waitFor()
    record('Display-only users have no create/data-maintenance/member-management buttons', await viewer.getByRole('button', { name: /创建独立大屏|维护数据|成员授权/ }).count() === 0)
    await viewer.clock.install()
    await viewer.goto(origin + '/t/' + tenant.id + '/report/telecom-screen?instance=' + manifest.instanceId)
    await viewer.getByTestId('kpi-olt').waitFor()
    await viewer.waitForFunction(() => document.querySelector('[data-testid=kpi-olt]')?.textContent.includes('73'))
    record('Published screen hides write controls for display-only users', await viewer.getByRole('button', { name: '数据配置', exact: true }).count() === 0)
    const ownerApi = await client(context, tenant, tenant.id)
    const path = '/work/screen-instances/' + manifest.instanceId
    const shared = await ownerApi(path + '/members')
    try {
      const current = await ownerApi(path)
      await ownerApi(path + '/members', { revision: current.revision, members: shared.filter(m => m.userId !== tenant.users.viewer.id).map(({ userId, accessRole }) => ({ userId, accessRole })) })
    await viewer.clock.fastForward(61000)
      await viewer.waitForFunction(() => document.querySelector('[data-testid=kpi-olt]')?.textContent.includes('--'))
      record('Revoked live viewer loses already-loaded customer values after the next access check')
    } finally {
      const current = await ownerApi(path)
      await ownerApi(path + '/members', { revision: current.revision, members: shared.map(({ userId, accessRole }) => ({ userId, accessRole })) })
    }
    await viewerContext.close()
    const other = manifest.tenants[1], foreignContext = await browser.newContext()
    const foreignPage = await foreignContext.newPage(); watch(foreignPage)
    await login(foreignPage, other, other.id)
    await foreignPage.goto(origin + '/t/' + other.id + '/report/telecom-screen?instance=' + manifest.instanceId)
    await foreignPage.getByTestId('kpi-olt').waitFor()
    await foreignPage.waitForFunction(() => document.querySelector('.source-badge')?.textContent.includes('异常'))
    record('Direct foreign-customer URL cannot show demo or previous customer values', (await foreignPage.getByTestId('kpi-olt').innerText()).includes('--'))
    await foreignContext.close()

    const platformContext = await browser.newContext({ viewport: { width: 1560, height: 1000 } })
    const platform = await platformContext.newPage()
    const admin = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
    await login(platform, admin, 1)
    await platform.goto(origin + '/t/1/system/tenant/package')
    await platform.getByRole('button', { name: /新增/ }).first().click()
    await platform.getByRole('checkbox', { name: '独立客户大屏', exact: true }).waitFor({ state: 'attached' })
    await platform.locator('.module-picker').getByText('独立客户大屏', { exact: true }).waitFor()
    record('Native tenant-package form exposes independent screen subscription')
    await platform.screenshot({ path: folder + '/qa/product-package.png', fullPage: true })
    await platform.goto(origin + '/t/1/screen/instances')
    await platform.getByTestId('screen-management').waitFor()
    await platform.getByRole('button', { name: '创建独立大屏', exact: true }).waitFor()
    record('Platform administrator can use the same management menu without replacing the delivered demo')
    await platform.screenshot({ path: folder + '/qa/product-platform-management.png', fullPage: true })
    await platformContext.close()
    record('Customer screen workflows never request platform business datasets', businessCalls.length === 0)
    record('No browser exceptions in customer workflows', errors.length === 0)
    fs.writeFileSync(folder + '/product-ui-verification.json', JSON.stringify({ checks, errors, businessCalls, origin, createdId, testedAt: new Date().toISOString() }, null, 2))
  } catch (error) {
    await page.screenshot({ path: folder + '/qa/product-ui-error.png', fullPage: true }).catch(() => {})
    console.error(JSON.stringify({ errors, businessCalls, page: page.url(), createdId })); throw error
  } finally { await browser.close() }
})().catch(error => { console.error(error.stack); process.exitCode = 1 })
