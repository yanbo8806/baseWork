const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict')
const origin = 'http://localhost:8080'
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1480, height: 1000 } })
  const checks = [], errors = [], writes = []
  const check = (name, value = true) => { assert.ok(value, name); checks.push(name); console.log('PASS', name) }
  const fulfill = (route, data) => route.fulfill({ status: 200, contentType: 'application/json', json: { code: 0, data } })
  if (process.env.WORK_UI_BUILD_DIR) {
    const build = path.resolve(process.env.WORK_UI_BUILD_DIR)
    await context.route(origin + '/**', route => {
      const request = route.request(), url = new URL(request.url())
      const relative = request.isNavigationRequest() && !url.pathname.startsWith('/go-view/') && !url.pathname.startsWith('/tourism-screen/') ? 'index.html' : url.pathname.slice(1)
      const file = path.resolve(build, relative)
      if (file.startsWith(build + path.sep) && fs.existsSync(file) && fs.statSync(file).isFile()) return route.fulfill({ path: file })
      return route.continue()
    })
  }
  await context.route('**/admin-api/**', route => {
    const request = route.request(), pathname = new URL(request.url()).pathname
    if (!['GET', 'HEAD'].includes(request.method()) && !pathname.startsWith('/admin-api/system/auth/')) {
      writes.push(pathname); return route.abort('blockedbyclient')
    }
    return route.continue()
  })
  const page = await context.newPage()
  page.on('pageerror', e => errors.push(e.message))
  try {
    const account = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
    await page.goto(origin + '/t/1/login')
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.getByText('已开通能力', { exact: true }).waitFor({ timeout: 40000 })
    let loginLogAuth = false
    page.on('request', r => { if (r.url().includes('/system/login-log/page')) loginLogAuth = !!r.headers().authorization })
    await page.goto(origin + '/t/1/system/log/login-log')
    await page.locator('.el-table__row').first().waitFor({ timeout: 25000 })
    check('login log page sends authentication and loads actual records', loginLogAuth)

    const a = { id: 'fixture-a', name: '慢记录 A.png', task: 'table', mode: 'page', status: 'completed', created: 1, updated: 1, model: 'fixture', result: { markdown: '记录 A 原文', tables: [], warnings: [], durationSeconds: 1 } }
    const b = { ...a, id: 'fixture-b', name: '快记录 B.png', result: { ...a.result, markdown: '记录 B 原文', json: { company: '测试企业', amount: 120 } } }
    let releaseA, sourceRelease, posts = [], failPost = false
    await page.route('**/admin-api/work/ocr/**', async route => {
      const r = route.request(), p = new URL(r.url()).pathname
      if (p.endsWith('/status')) return fulfill(route, { available: true, regionAvailable: true, model: 'fixture', message: '' })
      if (p.endsWith('/jobs') && r.method() === 'GET') return fulfill(route, [a,b])
      if (p.endsWith('/jobs') && r.method() === 'POST') {
        posts.push(r.postDataJSON())
        if (failPost) return route.fulfill({ json: { code: 503, msg: '模拟响应丢失，可安全重试' } })
        return fulfill(route, b)
      }
      if (p.endsWith('/fixture-a')) { await new Promise(resolve => { releaseA = resolve }); return fulfill(route, a) }
      if (p.endsWith('/fixture-b')) return fulfill(route, b)
      if (p.endsWith('/download/json')) return route.fulfill({ contentType: 'application/json', body: JSON.stringify(b.result.json) })
      if (p.endsWith('/download/source')) {
        await new Promise(resolve => { sourceRelease = resolve })
        return route.fulfill({ contentType: 'image/png', body: fs.readFileSync('app/yudao-ui-admin-vue3/public/ocr-samples/purchase-table.png') })
      }
      return route.continue()
    })
    await page.goto(origin + '/t/1/ai1/ocr')
    await page.locator('.ocr-history>button').filter({ hasText: a.name }).click()
    await page.waitForTimeout(80)
    await page.locator('.ocr-history>button').filter({ hasText: b.name }).click()
    await page.locator('.result-meta strong').filter({ hasText: b.name }).waitFor()
    assert.ok(releaseA); releaseA(); await page.waitForTimeout(200)
    check('slow OCR selection cannot overwrite the latest selected document', (await page.locator('.result-meta strong').innerText()) === b.name)
    await page.evaluate(() => {
      Object.defineProperty(navigator, 'clipboard', { configurable: true, value: undefined })
      document.execCommand = () => false
      Object.defineProperty(crypto, 'randomUUID', { configurable: true, value: undefined })
    })
    await page.getByRole('button', { name: '复制文字', exact: true }).click()
    const manual = page.getByRole('dialog', { name: '复制识别文字', exact: true })
    await manual.waitFor()
    assert.equal(await manual.getByRole('textbox').inputValue(), b.result.markdown)
    await manual.getByRole('textbox').click()
    check('OCR offers complete selectable text when clipboard permission is unavailable', await manual.getByRole('textbox').evaluate(el => el.value.slice(el.selectionStart, el.selectionEnd)) === b.result.markdown)
    await page.keyboard.press('Escape')
    const download = page.waitForEvent('download')
    await page.getByRole('button', { name: '下载 JSON', exact: true }).click()
    const file = await download; await file.saveAs('.runtime/project-review-ocr.json')
    check('OCR JSON export produces a valid JSON file', JSON.parse(fs.readFileSync('.runtime/project-review-ocr.json', 'utf8')).amount === 120)
    await page.getByRole('tab', { name: '原始资料', exact: true }).click()
    await page.getByRole('button', { name: '加载原始资料用于核对', exact: true }).click()
    await page.waitForTimeout(80)
    await page.locator('.ocr-history>button').filter({ hasText: a.name }).click()
    await page.waitForTimeout(80); releaseA(); await page.waitForTimeout(100)
    assert.ok(sourceRelease); sourceRelease(); await page.waitForTimeout(100)
    await page.getByRole('tab', { name: '原始资料', exact: true }).click()
    check('late original-file download cannot be shown against a different OCR document', await page.locator('.original-image').count() === 0)
    await page.locator('input[type=file]').setInputFiles({ name: 'UPPER.PDF', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 fixture') })
    await page.locator('.task-grid button').filter({ hasText: '提取关键信息' }).click()
    await page.getByRole('button', { name: '开始识别', exact: true }).click()
    await page.getByText('字段提取与问答请上传图片', { exact: true }).waitFor()
    check('uppercase PDF is rejected for image-only tasks before submission', posts.length === 0)
    await page.getByRole('button', { name: '采购清单', exact: true }).click()
    await page.getByText('purchase-table.png', { exact: true }).first().waitFor()
    failPost = true
    await page.getByRole('button', { name: '开始识别', exact: true }).click()
    await page.getByText('模拟响应丢失，可安全重试', { exact: true }).first().waitFor()
    await page.getByRole('button', { name: '开始识别', exact: true }).click()
    await page.waitForTimeout(250)
    check('LAN HTTP can generate a valid idempotency key without randomUUID', posts.length === 2 && /^[A-Za-z0-9_-]{16,100}$/.test(posts[0].requestKey))
    check('retry of unchanged OCR input reuses the original request key', posts[0].requestKey === posts[1].requestKey)

    await page.goto(origin + '/t/1/report/examples')
    await page.getByRole('button', { name: '全屏演示', exact: true }).waitFor()
    await page.evaluate(() => { document.querySelector('.screen-example').requestFullscreen = () => Promise.reject(new Error('denied')) })
    await page.getByRole('button', { name: '全屏演示', exact: true }).click()
    await page.getByText('浏览器未允许全屏，请使用独立窗口演示', { exact: true }).waitFor()
    check('denied fullscreen gives an actionable message without an unhandled rejection')

    await page.goto(origin + '/t/1/system/user')
    await page.locator('.el-table').waitFor()
    await page.route('**/admin-api/system/auth/get-permission-info', route => route.fulfill({ json: { code: 401, msg: 'expired fixture' } }))
    await page.route('**/admin-api/system/auth/refresh-token**', route => route.fulfill({ json: { code: 400, msg: '无效的刷新令牌' } }))
    await page.reload()
    await page.locator('input[type=password]:visible').waitFor({ timeout: 15000 })
    check('expired session with cached roles returns to its own tenant login', new URL(page.url()).pathname === '/t/1/login')
    check('no browser exceptions or real business writes', errors.length === 0 && writes.length === 0)
    fs.writeFileSync('.runtime/project-boundaries-ui.json', JSON.stringify({ checks, errors, writes }, null, 2))
  } catch (error) {
    await page.screenshot({ path: '.runtime/project-boundaries-ui-error.png', fullPage: true }).catch(() => {})
    console.error(JSON.stringify({ errors, writes, url: page.url(), text: (await page.locator('body').innerText().catch(() => '')).slice(-1800) }))
    throw error
  } finally { await browser.close() }
})().catch(error => { console.error(error.stack); process.exitCode = 1 })
