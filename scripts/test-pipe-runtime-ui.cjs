const fs = require('node:fs'), assert = require('node:assert/strict')
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const root = '.runtime/pipe-erp', base = 'http://pipe-http.test:8190', apiBase = 'http://127.0.0.1:8190'
const admin = JSON.parse(fs.readFileSync(root + '/instance/bootstrap-admin.json', 'utf8'))
const qa = JSON.parse(fs.readFileSync(root + '/qa-accounts.json', 'utf8'))
const installation = JSON.parse(fs.readFileSync(root + '/instance/installation.json', 'utf8'))
assert.equal(installation.company, '管材ERP验收企业'); assert.equal(qa.purpose, 'pipe-erp-qa')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--host-resolver-rules=MAP pipe-http.test 127.0.0.1', '--no-proxy-server'] })
  const checks = [], errors = [], contexts = []
  const check = (name, ok = true) => { assert.ok(ok, name); checks.push(name); console.log('PASS', name) }
  async function api(account, path, data, raw = false) {
    const response = await account.request.fetch(apiBase + '/admin-api' + path, { method: data ? 'POST' : 'GET', headers: account.headers, data })
    const result = await response.json(); if (raw) return result; assert.equal(result.code, 0, path + ': ' + result.msg); return result.data
  }
  async function actor(account, options = {}) {
    const context = await browser.newContext({ viewport: { width: 390, height: 844 }, ...options }); contexts.push(context)
    const page = await context.newPage(); page.setDefaultTimeout(30000); page.on('pageerror', error => errors.push(error.message))
    const login = await (await context.request.post(apiBase + '/admin-api/system/auth/login', { headers: { 'tenant-id': String(installation.tenantId) }, data: { username: account.username, password: account.password } })).json()
    assert.equal(login.code, 0)
    const result = { context, page, request: context.request, headers: { Authorization: 'Bearer ' + login.data.accessToken, 'tenant-id': String(installation.tenantId) } }
    await page.goto(base + '/login'); await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password); await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(url => !url.pathname.endsWith('/login'), { timeout: 90000 })
    return result
  }
  const settle = async page => { await page.getByTestId('pipe-workbench').waitFor(); await page.waitForFunction(() => document.querySelector('.pipe-shell')?.getAttribute('aria-busy') === 'false') }
  try {
    const manager = await actor(admin, { viewport: { width: 1440, height: 1000 } })
    const secure = await manager.page.evaluate(() => ({ secure: isSecureContext, uuid: typeof crypto.randomUUID, random: typeof crypto.getRandomValues }))
    check('Actual HTTP origin reproduces missing randomUUID without overriding crypto', !secure.secure && secure.uuid === 'undefined' && secure.random === 'function')
    const course = await api(manager, '/work/pipe/courses', { title: '兼容回归·岗位技能 ' + Date.now(), courseType: 'SKILL', roleName: '挤出操作工', version: '1.0', content: '发现壁厚异常，隔离并报告。', passScore: 80, questions: [{ id: 'q1', prompt: '壁厚异常如何处理？', options: ['隔离并报告', '继续发货'], correct: 0 }] })
    await api(manager, '/work/pipe/courses/' + course + '/publish', {}); await api(manager, '/work/pipe/courses/' + course + '/assign', { employeeIds: [qa.worker.employeeId], dueDate: new Date().toLocaleDateString('sv-SE', { timeZone: 'Asia/Shanghai' }) })
    const worker = await actor(qa.worker), page = worker.page
    await page.goto(base + '/pipe/mobile?tab=courses'); await settle(page); await page.getByRole('button', { name: '查看 / 学习', exact: true }).first().click(); await page.locator('.course-content').waitFor()
    check('Worker opens assigned training on ordinary HTTP', await page.locator('.question').count() === 1)
    check('Student payload hides answer key', !(await api(worker, '/work/pipe/courses/' + course)).questions[0].hasOwnProperty('correct'))
    await page.getByRole('button', { name: '提交答卷', exact: true }).click(); await page.getByRole('alert').filter({ hasText: '请完成学习确认' }).waitFor()
    check('Exam rejects submission before learning and retains the course')
    await page.getByRole('button', { name: '已学习并确认', exact: true }).click(); await page.getByText('已记录学习确认', { exact: true }).waitFor()
    await page.getByRole('button', { name: '提交答卷', exact: true }).click(); await page.getByRole('alert').filter({ hasText: '请完成所有题目' }).waitFor()
    check('Empty answer is explained inside the drawer')
    await page.locator('.question').getByText('继续发货', { exact: true }).click(); await page.getByRole('button', { name: '提交答卷', exact: true }).click()
    await page.getByRole('alert').filter({ hasText: '成绩 0 分' }).waitFor(); check('Wrong answer produces a persisted failed attempt')
    await page.locator('.question').getByText('隔离并报告', { exact: true }).click(); await page.getByRole('button', { name: '提交答卷', exact: true }).click()
    await page.getByRole('alert').filter({ hasText: '成绩 100 分' }).waitFor(); check('Retake completes successfully without randomUUID')
    let records = (await api(manager, '/work/pipe/training-records')).filter(row => row.courseId === course)
    check('Learning confirmation and both exam attempts are retained', records.length === 2 && records.every(row => row.learnedAt) && records.some(row => row.score === 0) && records.some(row => row.score === 100))
    check('390px training drawer has no horizontal overflow', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2))
    await page.screenshot({ path: root + '/customer/http-training-passed.png', fullPage: true })
    const legacy = await actor(qa.worker)
    await legacy.context.addInitScript(() => Object.defineProperty(window, 'crypto', { configurable: true, value: undefined }))
    await legacy.page.goto(base + '/pipe/mobile?tab=courses'); await settle(legacy.page)
    await legacy.page.getByRole('button', { name: '查看 / 学习', exact: true }).first().click(); await legacy.page.locator('.course-content').waitFor()
    await legacy.page.locator('.question').getByText('隔离并报告', { exact: true }).click(); await legacy.page.getByRole('button', { name: '提交答卷', exact: true }).click()
    await legacy.page.getByRole('alert').filter({ hasText: '成绩 100 分' }).waitFor(); check('Business request key fallback works even without Web Crypto')
    await manager.page.goto(base + '/pipe/workbench?tab=courses'); await settle(manager.page)
    await manager.page.getByRole('button', { name: '查看 / 学习', exact: true }).first().click(); await manager.page.locator('.course-content').waitFor()
    check('Unassigned administrator previews course without invalid exam actions', await manager.page.getByText('课程预览。发布并分配后，员工可从自己的账号学习和考试。', { exact: true }).count() === 1 && await manager.page.getByRole('button', { name: '提交答卷', exact: true }).count() === 0)
    let verifier
    await manager.page.route('**/admin-api/work/pipe-auth/authorize', async route => { verifier = route.request().postDataJSON().verifier; await route.fulfill({ json: { code: 0, data: { state: 'fixture', url: base + '/oauth-fixture' } } }) })
    await manager.page.route(base + '/oauth-fixture', route => route.fulfill({ contentType: 'text/html', body: 'Local OAuth fixture' }))
    await manager.page.goto(base + '/pipe-login'); await manager.page.waitForURL('**/oauth-fixture')
    check('HTTP WeCom verifier retains cryptographic randomness', /^[0-9a-f]{64}$/.test(verifier))
    await legacy.page.goto(base + '/pipe-login'); await legacy.page.getByText('当前浏览器无法生成安全登录校验码，请使用支持 Web Crypto 的浏览器', { exact: true }).waitFor()
    check('WeCom login fails explicitly when secure randomness is unavailable')
    await page.goto(base + '/pipe/mobile?tab=courses'); await settle(page)
    const marker = 'credential-fixture-' + Date.now()
    const posted = page.waitForResponse(response => response.url().endsWith('/work/pipe/client-errors') && response.request().method() === 'POST')
    await page.evaluate(marker => { const error = new TypeError('crypto.randomUUID is not a function password=' + marker); window.dispatchEvent(new ErrorEvent('error', { error, message: error.message, filename: location.origin + '/assets/fixture.js?token=' + marker, lineno: 17, colno: 2 })) }, marker)
    const response = await posted; check('Frontend diagnostic automatically reaches authenticated server', (await response.json()).code === 0)
    await page.waitForFunction(() => Object.keys(localStorage).filter(key => key.startsWith('pipe-client-errors:')).some(key => JSON.parse(localStorage.getItem(key) || '[]').some(row => row.fault === 'randomUUID' && row.sent)))
    let logs = await api(manager, '/work/pipe/client-errors'), event = logs.find(row => row.fault === 'randomUUID' && row.line === 17)
    check('Server persists useful diagnostic metadata without credentials', event && event.path === '/pipe/mobile' && event.source === '/assets/fixture.js' && !JSON.stringify(logs).includes(marker))
    const local = await page.evaluate(() => { const key = Object.keys(localStorage).find(key => key.startsWith('pipe-client-errors:')); return key && localStorage.getItem(key) })
    check('Browser keeps bounded sanitized diagnostics', !!local && !local.includes(marker) && JSON.parse(local).length <= 50)
    check('Ordinary worker cannot read other users diagnostics', (await api(worker, '/work/pipe/client-errors', undefined, true)).code === 403)
    await page.goto(base + '/pipe/mobile?tab=attendance'); await settle(page)
    const clock = page.locator('.attendance-card').getByRole('button', { name: /打卡/ })
    if (await clock.count() && await clock.isEnabled()) {
      await clock.click(); await page.locator('.page-error').filter({ hasText: '定位打卡需要 HTTPS' }).waitFor()
      check('HTTP location restriction produces a clear actionable message')
    }
    await manager.page.goto(base + '/pipe/advanced?tab=capture'); await manager.page.getByTestId('pipe-advanced').waitFor()
    await manager.page.getByRole('button', { name: '开始录音', exact: true }).click()
    await manager.page.getByTestId('pipe-advanced').getByRole('alert').filter({ hasText: '录音需要 HTTPS 或本机 localhost' }).waitFor()
    check('HTTP microphone restriction does not throw a JavaScript exception')
    await manager.page.goto(base + '/pipe/workbench?tab=audit'); await settle(manager.page); await manager.page.getByTestId('pipe-client-errors').getByText('浏览器兼容', { exact: true }).first().waitFor()
    const download = manager.page.waitForEvent('download'); await manager.page.getByRole('button', { name: '导出故障日志', exact: true }).click()
    const output = await download; await output.saveAs(root + '/customer/client-error-export.json'); check('Administrator can see and export persisted client logs', output.suggestedFilename().endsWith('.json'))
    check('No uncaught JavaScript errors in exercised workflows', errors.length === 0)
    fs.writeFileSync(root + '/customer/runtime-ui-verification.json', JSON.stringify({ version: installation.version, origin: base, actualInsecureOrigin: true, checks, count: checks.length, errors, courseId: course }, null, 2))
  } catch (error) {
    for (let i = 0; i < contexts.length; i++) for (const page of contexts[i].pages()) await page.screenshot({ path: root + '/customer/runtime-ui-failure-' + i + '.png', fullPage: true }).catch(() => {})
    throw error
  } finally { for (const context of contexts) await context.close(); await browser.close() }
})().catch(error => { console.error(error.stack); process.exit(1) })
