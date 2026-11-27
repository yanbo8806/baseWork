// Inspect live presentation routes without creating or changing business records.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs')
const routes = [
  ['/crm/statistics/funnel', '销售漏斗'], ['/crm/statistics/portrait', '客户画像'],
  ['/crm/statistics/performance-target', '业绩达成'], ['/crm/clue', '线索管理'],
  ['/crm/contract', '合同管理'], ['/crm/receivable', '回款管理'],
  ['/erp/purchase/order', '采购订单'], ['/erp/stock/stock', '产品库存'],
  ['/bpm/manager/model', '流程模型'], ['/bpm/manager/form', '流程表单'],
  ['/bpm/task/create', '发起流程'], ['/bpm/task/todo', '审批待办'],
  ['/system/role', '角色权限'], ['/system/tenant/package', '租户套餐'],
  ['/system/log/operate-log', '操作审计'], ['/system/messages/notify/notify-message', '站内消息'],
  ['/infra/build', '可视化表单'], ['/infra/codegen', '代码生成'],
  ['/infra/job', '定时任务'], ['/infra/config', '动态配置'],
  ['/infra/monitors/redis', '缓存监控'], ['/infra/swagger', 'API文档'],
  ['/ai1/knowledge', '知识库'], ['/ai1/skill', '技能库'],
  ['/ai1/integrations', 'MCP配置'], ['/ai1/research', '研发任务'],
  ['/iot/overview', '三维设备总览'], ['/iot/video', '视频'],
  ['/iot/operation/ota/firmware', '固件升级'], ['/iot/rule/data-rule', '数据流转'],
  ['/work-mobile', '移动工作台']
]

;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })
  const checks = [], errors = []
  let activeRoute = 'login'
  page.on('pageerror', e => errors.push({ route: activeRoute, message: e.message.slice(0, 220) }))
  page.on('response', async r => {
    if (!r.url().includes('/admin-api/')) return
    const route = activeRoute
    try {
      const data = await r.json()
      if (data.code) errors.push({ route, path: new URL(r.url()).pathname, code: data.code, message: String(data.msg).slice(0, 200) })
    } catch {}
  })
  try {
    await page.goto('http://localhost:8080/t/1/login')
    await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.getByText('已审核订单金额', { exact: true }).waitFor({ timeout: 40000 })
    for (const [route, name] of routes) {
      activeRoute = route
      const start = errors.length
      try {
        await page.goto('http://localhost:8080/t/1' + route, { waitUntil: 'domcontentloaded', timeout: 20000 })
        await page.waitForTimeout(1400)
        const body = await page.locator('body').innerText()
        const missing = body.includes('抱歉，您访问的页面不存在') || body.includes('抱歉，您无权访问该页面')
        const frames = []
        for (const frame of page.frames().slice(1)) {
          const frameURL = frame.url()
          const text = await frame.locator('body').innerText({ timeout: 2000 }).catch(() => '')
          frames.push({ url: frameURL.split('?')[0], unavailable: /404|not found|无法访问|拒绝了我们的连接/i.test(text), preview: text.slice(0, 110) })
        }
        const result = { route, name, pageLoaded: !missing, currentErrors: errors.slice(start), frames,
          empty: body.includes('暂无数据') || body.includes('No Data'),
          visibleControls: (await page.getByRole('button').allTextContents()).map(x => x.trim()).filter(Boolean).slice(-12) }
        checks.push(result)
        console.log(JSON.stringify(result))
        if (['/infra/build', '/bpm/manager/model', '/crm/statistics/funnel', '/erp/stock/stock'].includes(route))
          await page.screenshot({ path: '.runtime/demo-audit-' + route.replaceAll('/', '_') + '.png', fullPage: true, animations: 'disabled' })
      } catch (e) {
        checks.push({ route, name, pageLoaded: false, message: e.message.slice(0, 220) })
        console.log('CHECK_FAILED', route, e.message.slice(0, 150))
      }
      fs.writeFileSync('.runtime/demo-page-audit.json', JSON.stringify({ checkedAt: new Date().toISOString(), checks, errors }, null, 2))
    }
    console.log('DONE', checks.length, 'routes;', errors.length, 'browser/API errors')
  } finally { await browser.close() }
})().catch(e => { console.error(e.stack); process.exit(1) })
