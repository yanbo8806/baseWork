// Exercise the real Vue routes with browser-local API fixtures and no model calls.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')

const origin = process.argv[2] || 'http://127.0.0.1:5187'
const folder = path.resolve(__dirname, '../.runtime/employee-ui-qa')
const check = (name, result) => {
  assert.ok(result, name)
  console.log('PASS', name)
}
const tenantPath = '/t/1/ai1/'
const brand = {
  schemaVersion: 1,
  name: 'Work工作台',
  tenantId: 1,
  tenantName: '界面验证企业',
  titles: { 客户经理助手: '客户顾问' }
}
const names = [
  ['经营分析专家', '分析可见订单和商机，整理经营表现及下一步跟进建议。'],
  ['客户经理助手', '准备客户拜访提纲，梳理需求和后续跟进事项。'],
  ['设备运维专家', '查看设备和告警，安排排查顺序。'],
  ['园区值班助手', '整理值班记录，跟进园区交接事项。'],
  ['制度问答专家', '查找差旅与报销制度，并标明适用条件。'],
  ['办公写作助手', '起草周报、会议通知和办公材料。'],
  ['综合助手', '梳理会议议题与准备工作，协调跨时区安排。'],
  ['出行秘书', '根据会议地点、交通方式和路况规划出行。'],
  ['合作方尽调专家', '核查企业主体、关联公司和合作风险。'],
  ['研发协作专家', '派发研发任务、查看代码修改和测试结果。'],
  ['图片与资料整理专家', '识别扫描件或 PDF，核对原文并导出表格。'],
  ['档案助理', '按项目整理档案目录。']
]
const agents = names.map(([name, introduction], i) => ({
  id: i + 1,
  name,
  introduction,
  status: 0,
  modelId: 1,
  providerId: 1,
  modelName: 'DeepSeek',
  providerName: '企业模型服务',
  knowledgeBaseIds: i < 6 ? [1] : [],
  skillIds: i % 3 ? [1] : [],
  mcpIds: i >= 6 && i < 9 ? [2] : [],
  createTime: 1754632000000
}))
const menuRows = [
  ['工作总览', 'overview', 'work/ai/index', 'WorkAi'],
  ['数字员工与专家', 'agent', 'ai1/agent/index', 'Ai1Agent'],
  ['专家会话', 'session', 'ai1/session/index', 'Ai1Session'],
  ['工具与服务接入', 'integrations', 'work/ai/integrations', 'WorkAiIntegrations'],
  ['资料整理', 'ocr', 'work/ai/ocr', 'WorkOcrExpert'],
  ['研发协作专家', 'research', 'work/ai/research', 'WorkHarnessExpert']
]
const menus = [
  {
    id: 9,
    parentId: 0,
    path: '/ai1',
    name: 'AI 智能中心',
    icon: 'ep:magic-stick',
    visible: true,
    alwaysShow: true,
    children: menuRows.map(([name, path, component, componentName], i) => ({
      id: i + 10,
      parentId: 9,
      name,
      path,
      component,
      componentName,
      visible: true,
      keepAlive: true
    }))
  }
]

async function startPage(browser, permissions) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 960 } })
  const errors = [],
    calls = []
  const state = { directoryFails: false, integrationsFail: false, empty: false }
  page.on('pageerror', (err) => errors.push(err.message))
  for (const name of ['work-logo.svg', 'work-avatar.svg']) {
    await page.route('**/branding/assets/' + name, (route) =>
      route.fulfill({
        path: path.resolve(__dirname, '../branding/assets', name),
        contentType: 'image/svg+xml'
      })
    )
  }
  await page.route('**/admin-api/**', async (route) => {
    const url = new URL(route.request().url()),
      api = url.pathname.slice('/admin-api'.length)
    const reply = (data) => route.fulfill({ json: { code: 0, data } })
    const fail = () => route.fulfill({ json: { code: 500, msg: '接口暂不可用' } })
    calls.push(api)
    if (api === '/work/deployment') return reply({ mode: 'saas' })
    if (api.startsWith('/work/brand/')) return reply(brand)
    if (api === '/system/tenant/get-id-by-name') return reply(1)
    if (api === '/system/auth/login')
      return reply({ accessToken: 'ui-fixture', refreshToken: 'ui-fixture' })
    if (api === '/system/auth/get-permission-info')
      return reply({ user: { id: 1, nickname: '演示账号' }, roles: [], permissions, menus })
    if (api === '/system/dict-data/simple-list')
      return reply(
        ['开启', '关闭'].map((label, i) => ({ dictType: 'common_status', value: String(i), label }))
      )
    if (api === '/ai1/agent/page' || api === '/ai1/agent/simple-list') {
      if (state.directoryFails) return fail()
      const list = state.empty
        ? []
        : agents.filter((a) => a.name.includes(url.searchParams.get('name') || ''))
      if (api.endsWith('simple-list'))
        return reply(
          list.map(({ id, name, introduction, modelName }) => ({
            id,
            name,
            introduction,
            modelName
          }))
        )
      const size = Number(url.searchParams.get('pageSize')),
        start = (Number(url.searchParams.get('pageNo')) - 1) * size
      return reply({ list: list.slice(start, start + size), total: list.length })
    }
    if (api === '/ai1/home/summary') return reply({ skillCount: 5, modelCount: 2 })
    if (api === '/work/integrations') {
      if (state.integrationsFail) return fail()
      return reply([
        { code: 'baidu', configured: true, enabled: false, requiresKey: true },
        { code: 'time', configured: true, enabled: true, requiresKey: false },
        { code: 'qcc-company', configured: false, enabled: false, requiresKey: true }
      ])
    }
    if (api === '/ai1/session/my-list')
      return reply([
        { id: 74, agentId: Number(url.searchParams.get('agentId')), title: '会议准备清单' }
      ])
    if (api === '/ai1/session/message/my-list')
      return reply([
        {
          id: 100,
          sessionId: 74,
          role: 'assistant',
          content: '已整理会议准备事项。',
          status: 1,
          createTime: 1754632000000
        }
      ])
    if (api.endsWith('simple-list') || api === '/work/ai/tool-calls') return reply([])
    if (api.includes('unread-count')) return reply(0)
    return reply([])
  })
  await page.goto(origin + tenantPath + 'overview', { timeout: 90000 })
  const password = page.locator('input[type=password]:visible')
  await password.waitFor({ timeout: 90000 })
  await password.fill('ui-fixture')
  await page.getByRole('button', { name: '登录', exact: true }).click()
  await page.locator('.expert-card').first().waitFor({ timeout: 60000 })
  return { page, state, calls, errors }
}

async function verify() {
  fs.mkdirSync(folder, { recursive: true })
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  try {
    const { page, state, calls, errors } = await startPage(browser, ['*:*:*'])
    const cards = page.locator('.expert-card')
    const search = page.getByRole('textbox', { name: '搜索数字员工' })
    const refresh = page.getByRole('button', { name: '刷新', exact: true })
    const directory = () => page.goto(origin + tenantPath + 'overview')
    const snapshot = (name) =>
      page.screenshot({ path: path.join(folder, name + '.png'), animations: 'disabled' })
    check(
      'workspace and assistant share one card',
      (await cards.count()) === agents.length &&
        (await cards.filter({ hasText: '图片与资料整理' }).getByRole('button').count()) === 2
    )
    check(
      'enabled, disabled, and missing-key services are distinct',
      (await page.locator('.service-state').allTextContents()).join(',') ===
        '服务未启用,待配置 Key,服务已启用'
    )
    await snapshot('directory-desktop')
    await page.getByRole('button', { name: '经营业务', exact: true }).click()
    await search.fill('客户顾问')
    check(
      'combined filter matches tenant display name',
      (await cards.count()) === 1 && (await cards.first().innerText()).includes('客户顾问')
    )
    await search.fill('无匹配条目')
    await page.getByRole('button', { name: '清除筛选' }).click()
    check('empty search can restore every entry', (await cards.count()) === agents.length)
    await search.fill('扫描件')
    check('working description is searchable', (await cards.count()) === 1)
    await search.fill('')
    state.integrationsFail = true
    await refresh.click()
    await page.locator('.service-state').first().getByText('状态未知').waitFor()
    check('service failure leaves directory usable', (await cards.count()) === agents.length)
    state.integrationsFail = false
    state.directoryFails = true
    await refresh.click()
    await page.getByText('员工名单加载失败，可点击刷新重试。').waitFor()
    check('permitted workspaces survive directory failure', (await cards.count()) === 2)
    state.directoryFails = false
    await refresh.click()
    await cards.nth(agents.length - 1).waitFor()
    await page.setViewportSize({ width: 390, height: 844 })
    await page.locator('.el-message').first().waitFor({ state: 'hidden' })
    await snapshot('directory-mobile')
    check(
      '390px directory stays inside viewport',
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
    )
    await page.getByRole('button', { name: '按场景发起' }).click()
    check(
      'mobile shortcut brings scenarios into view',
      await page
        .locator('#scenario-title')
        .evaluate(
          (el) => el === document.activeElement && el.getBoundingClientRect().top < innerHeight
        )
    )
    await page.locator('.scenario').filter({ hasText: '跨时区会议' }).click()
    const draft = page.getByRole('textbox', { name: '会话问题' })
    await page.waitForFunction(() => document.querySelector('textarea')?.value.includes('伦敦'))
    check(
      'scenario opens an editable, unsent draft',
      (await draft.inputValue()).includes('伦敦') && !calls.includes('/ai1/session/create-my')
    )
    await draft.fill('')
    check(
      'blank conversation cannot send',
      await page.getByRole('button', { name: '发送', exact: true }).isDisabled()
    )
    await snapshot('conversation-mobile')
    await page.locator('.starter button').click()
    check(
      'starter focuses the composer',
      await draft.evaluate((el) => document.activeElement === el && el.value.includes('伦敦'))
    )
    await page.getByRole('button', { name: '展开会话列表' }).click()
    await page.getByRole('button', { name: '会议准备清单', exact: true }).click()
    await page.getByText('已整理会议准备事项。', { exact: true }).waitFor()
    check(
      'mobile history opens without squeezing the conversation',
      (await page.locator('#employee-session-list').isHidden()) &&
        (await page.getByRole('button', { name: '展开会话列表' }).isVisible())
    )
    await directory()
    await page.getByRole('button', { name: '我的会话', exact: true }).click()
    await page.getByRole('button', { name: '会议准备清单', exact: true }).waitFor()
    check(
      'my conversations opens the list directly on mobile',
      await page.locator('#employee-session-list').isVisible()
    )
    await page.setViewportSize({ width: 1440, height: 960 })
    await directory()
    await page.getByRole('button', { name: '管理专家配置' }).click()
    const employee = page.getByRole('textbox', { name: '员工名称' })
    await employee.fill('制度')
    await employee.press('Enter')
    await page.waitForFunction(
      () => document.querySelectorAll('.employee-admin .el-table__row').length === 1
    )
    check(
      'admin search uses the real query form',
      (await page.locator('.el-table__row').innerText()).includes('制度问答专家')
    )
    await page.getByRole('button', { name: '重置' }).click()
    await page.locator('.el-table__row').nth(9).waitFor()
    await snapshot('management-desktop')
    await page.setViewportSize({ width: 390, height: 844 })
    await page.locator('.el-table__expand-icon').first().click()
    check(
      'mobile management exposes row actions',
      await page.locator('.expanded-row').getByRole('button', { name: '编辑' }).isVisible()
    )
    await page.getByRole('button', { name: '新增数字员工' }).click()
    check(
      'employee editor fits mobile screen',
      await page.getByRole('dialog').evaluate((el) => {
        const b = el.getBoundingClientRect()
        return b.width <= innerWidth && b.left >= 0
      })
    )
    await page.getByRole('button', { name: '取 消' }).click()
    const limited = await startPage(browser, ['ai1:session:my'])
    check(
      'chat-only account loads the simple directory',
      limited.calls.includes('/ai1/agent/simple-list') &&
        !limited.calls.includes('/ai1/agent/page') &&
        !limited.calls.includes('/ai1/home/summary')
    )
    check(
      'chat-only account sees no restricted shortcuts',
      (await limited.page
        .getByRole('button', {
          name: /管理专家配置|打开资料整理|打开研发演示|配置地图与企查查 Key/
        })
        .count()) === 0
    )
    limited.state.empty = true
    await limited.page.getByRole('button', { name: '刷新', exact: true }).click()
    await limited.page.getByText('暂无可用的数字员工', { exact: true }).waitFor()
    check(
      'disabled or missing assistants cannot launch preset scenarios',
      (await limited.page.locator('.scenario').count()) === 0
    )
    assert.deepEqual([...errors, ...limited.errors], [])
    console.log('PASS no page errors')
  } finally {
    await browser.close()
  }
}
verify().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
