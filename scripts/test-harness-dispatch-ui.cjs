// Real browser submission through the platform API and actual Harness execution.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')

;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const page = await browser.newPage({ viewport: { width: 1500, height: 1120 }, acceptDownloads: true })
  const errors = [], checks = [], submissions = []
  const check = (name, condition = true) => { assert.ok(condition, name); checks.push(name); console.log('PASS', name) }
  page.on('pageerror', (error) => errors.push(error.message))
  page.on('request', (request) => {
    if (request.url().endsWith('/work/harness/tasks') && request.method() === 'POST') submissions.push(request.postDataJSON())
  })
  try {
    await page.goto('http://localhost:8080/t/1/login')
    await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 40000 })
    await page.goto('http://localhost:8080/t/1/ai1/research')
    const open = page.locator('.research-header').getByRole('button', { name: '派发任务', exact: true })
    await open.waitFor({ timeout: 30000 })
    await open.click()
    const dialog = page.getByRole('dialog', { name: '派发研发任务' })
    await dialog.waitFor()
    const title = dialog.getByPlaceholder('例如：客户跟进优先级小工具')
    const description = dialog.getByPlaceholder('说明要解决的问题、输入、预期输出和特殊情况。')
    const acceptance = dialog.getByPlaceholder('写出可核对的结果，例如：排序正确、不修改原数组、无效输入抛错。')
    await dialog.getByRole('button', { name: '提交并执行', exact: true }).click()
    await dialog.getByText('请填写任务名称', { exact: true }).waitFor()
    check('form requires task title, requirements and acceptance before dispatch', submissions.length === 0 && await dialog.locator('.el-form-item__error').count() === 3)
    check('blank workspace is the default', (await dialog.locator('.el-select').innerText()).includes('空白工作区'))
    await dialog.locator('.el-select').click()
    await page.getByRole('option', { name: '会议时间计算示例仓库', exact: true }).click()
    await dialog.getByRole('button', { name: '填入示例', exact: true }).click()
    check('dispatch can target an existing example workspace', (await description.inputValue()).includes('08:40'))
    await dialog.locator('.el-select').click()
    await page.getByRole('option', { name: '空白工作区 · Node.js 小工具', exact: true }).click()
    await dialog.getByRole('button', { name: '填入示例', exact: true }).click()
    const expected = { title: await title.inputValue(), description: await description.inputValue(), acceptanceCriteria: await acceptance.inputValue() }
    assert.ok(expected.description.includes('rankCustomers'))
    await dialog.getByRole('button', { name: '取消', exact: true }).click()
    await open.click()
    check('cancel and reopen preserve the draft', await title.inputValue() === expected.title && await description.inputValue() === expected.description)
    await page.screenshot({ path: '.runtime/harness-dispatch-form.png', fullPage: true, animations: 'disabled' })

    let failOnce = true
    const simulatedFailure = async (route) => {
      if (route.request().method() === 'POST' && failOnce) {
        failOnce = false
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ code: 503, msg: '测试：暂时无法连接执行服务' }) })
      } else await route.continue()
    }
    await page.route('**/work/harness/tasks', simulatedFailure)
    await dialog.getByRole('button', { name: '提交并执行', exact: true }).click()
    await page.getByText('测试：暂时无法连接执行服务', { exact: true }).waitFor()
    check('server error keeps user input available to retry', await dialog.isVisible() && await description.inputValue() === expected.description)
    await page.unroute('**/work/harness/tasks', simulatedFailure)

    const responsePromise = page.waitForResponse((r) => r.url().endsWith('/work/harness/tasks') && r.request().method() === 'POST')
    await dialog.getByRole('button', { name: '提交并执行', exact: true }).click()
    const response = await responsePromise, submitted = await response.json()
    assert.equal(submitted.code, 0, submitted.msg)
    const id = submitted.data.id
    check('retry after an ambiguous submission reuses its idempotency key', submissions.length === 2 && submissions[0].requestKey === submissions[1].requestKey)
    const headers = await response.request().allHeaders()
    const api = async (path, data) => {
      const reply = await page.request.fetch('http://localhost:8080/admin-api/work/harness' + path, {
        method: data ? 'POST' : 'GET', headers: { authorization: headers.authorization, 'tenant-id': headers['tenant-id'], 'content-type': 'application/json' }, data
      })
      return reply.json()
    }
    const duplicate = await api('/tasks', submissions[1])
    check('same submitted task is deduplicated by the server', duplicate.code === 0 && duplicate.data.id === id)
    const conflict = await api('/tasks', { ...submissions[1], title: '不得覆盖原任务' })
    check('different content cannot reuse a submitted task key', conflict.code !== 0)
    const earlyAccept = await api('/tasks/' + id + '/action', { action: 'accept' })
    check('unfinished task cannot be accepted', earlyAccept.code !== 0)
    for (const [name, patch] of [
      ['missing task title', { title: '  ' }],
      ['missing acceptance', { acceptanceCriteria: '' }],
      ['arbitrary workspace', { scenarioId: '../private' }],
      ['oversized requirements', { description: '中'.repeat(6001) }]
    ]) {
      const invalid = await api('/tasks', { ...submissions[1], requestKey: require('node:crypto').randomUUID(), ...patch })
      check('API rejects ' + name, invalid.code !== 0)
    }
    await dialog.waitFor({ state: 'hidden' })
    await page.getByRole('tab', { name: '任务要求', exact: true }).click()
    check('original requirements and acceptance displayed verbatim', (await page.locator('.requirement-text').nth(0).innerText()) === expected.description && (await page.locator('.requirement-text').nth(1).innerText()) === expected.acceptanceCriteria)
    await page.goto('http://localhost:8080/t/1/ai1/research?taskId=' + id)
    await page.locator('.detail-heading h2').getByText(expected.title, { exact: true }).waitFor({ timeout: 25000 })
    check('task title survives page reload with direct task URL')
    let task, previous, deadline = Date.now() + 350000
    while (Date.now() < deadline) {
      const result = await api('/tasks/' + id)
      assert.equal(result.code, 0)
      task = result.data
      if (previous !== task.status) { console.log('STATUS', task.status, 'tools=' + task.toolCalls); previous = task.status }
      if (!['queued', 'running', 'verifying', 'stopping'].includes(task.status)) break
      await new Promise((resolve) => setTimeout(resolve, 2000))
    }
    fs.writeFileSync('.runtime/harness-dispatch-verification.json', JSON.stringify({ checks, task, expected, errors }, null, 2))
    check('custom task completes real Harness work and reaches human review', task.status === 'review')
    check('submitted requirements persisted separately and unchanged', ['title', 'description', 'acceptanceCriteria'].every((key) => task[key] === expected[key]))
    check('authored tests are reported as authored tests', task.verification.mode === 'agent-tests' && task.verification.requiresManualReview && task.verification.testsUnchanged === undefined && task.baseline.notRun)
    check('syntax and actual non-placeholder tests pass', task.verification.ok && task.verification.syntaxOk && task.verification.passed > 0 && task.verification.todo === 0 && task.verification.skipped === 0)
    check('three deliverable files are available with genuine edits', task.files.length === 3 && task.files.every((file) => file.changed && file.after.trim() && task.diff.includes('--- a/' + file.name)))
    check('real tool execution and session recorded', task.toolCalls >= 3 && !!task.sessionId && task.events.some((event) => event.type === 'tool'))
    await page.getByRole('button', { name: '确认验收通过', exact: true }).waitFor({ timeout: 12000 })
    await page.getByRole('tab', { name: '代码修改', exact: true }).click()
    await page.locator('.diff').waitFor()
    check('code panel identifies all files and has no stray angle text', (await page.locator('.diff-toolbar').innerText()).includes('USAGE.md') && !(await page.locator('#pane-diff').innerText()).includes('\n>'))
    const downloading = page.waitForEvent('download')
    await page.getByRole('button', { name: '下载补丁', exact: true }).click()
    await (await downloading).saveAs('.runtime/harness-dispatch.patch')
    check('downloaded patch contains source, tests and instructions', ['app.mjs', 'app.test.mjs', 'USAGE.md'].every((file) => fs.readFileSync('.runtime/harness-dispatch.patch', 'utf8').includes('--- a/' + file)))
    const sourceDetails = page.locator('#pane-diff details').filter({ hasText: 'app.mjs · 查看完整文件前后对比' })
    await sourceDetails.locator('summary').click()
    const fileDownload = page.waitForEvent('download')
    await sourceDetails.getByRole('button', { name: '下载文件', exact: true }).click()
    const file = await fileDownload
    check('individual deliverable is downloadable', file.suggestedFilename() === 'app.mjs')
    await file.saveAs('.runtime/harness-dispatch-app.mjs')
    await page.getByRole('tab', { name: '测试验收', exact: true }).click()
    check('page explains the human review requirement for generated tests', (await page.locator('#pane-tests').innerText()).includes('专家按需求编写测试') && (await page.locator('#pane-tests').innerText()).includes('# pass '))
    await page.getByRole('tab', { name: '任务要求', exact: true }).click()
    await page.locator('.research-header').scrollIntoViewIfNeeded()
    await page.screenshot({ path: '.runtime/harness-dispatch-result.png', fullPage: true })
    await page.setViewportSize({ width: 760, height: 1000 })
    check('narrow viewport has no horizontal overflow', await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2))
    check('no browser exceptions: ' + errors.join('; '), errors.length === 0)
    fs.writeFileSync('.runtime/harness-dispatch-verification.json', JSON.stringify({ checks, task, expected, errors }, null, 2))
    console.log('PASS', checks.length, 'dispatch checks; task retained for user review:', id)
  } catch (error) {
    await page.screenshot({ path: '.runtime/harness-dispatch-error.png', fullPage: true }).catch(() => {})
    throw error
  } finally { await browser.close() }
})().catch((error) => { console.error(error.stack); process.exit(1) })
