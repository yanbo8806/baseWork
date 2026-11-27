// Built-page checks with isolated fixture responses; no business records are written.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict')
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const target = process.env.SCREEN_REVIEW_TARGET || 'saas'
const origin = process.env.SCREEN_REVIEW_ORIGIN || (target === 'saas' ? 'http://127.0.0.1:5186' : 'http://127.0.0.1:5187')
const prefix = target === 'saas' ? '/t/1' : ''
const folder = '.runtime/screen-logic-review'
const fixtureId = '62e68ec4-ed14-49b8-a84c-6a2ad9887f5f'
const checks = [], errors = []
;(async () => {
  const { createTelecomDemo } = await import('../extensions/screen-kit/telecom-data.mjs')
  const { createSafetyDemo } = await import('../extensions/screen-kit/safety-data.mjs')
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const page = await browser.newPage({ viewport: { width: 1672, height: 941 } })
  page.on('pageerror', e => errors.push(e.message))
  const stored = JSON.parse(fs.readFileSync(target === 'saas' ? '.runtime/demo-accounts.json' : '.runtime/standalone/acceptance-account.json', 'utf8'))
  const account = target === 'saas' ? stored.admin : stored
  try {
    await page.goto(origin + prefix + '/login')
    await page.locator('input[placeholder*=用户名]:visible').fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(u => !u.pathname.endsWith('/login'))
    for (const kind of ['telecom', 'fire', 'geology', 'government']) {
      const data = kind === 'telecom' ? createTelecomDemo() : createSafetyDemo(kind + '-v1')
      const rows = kind === 'telecom' ? data.issues : kind === 'fire' ? data.charts.fireTypes : kind === 'geology' ? data.charts.alertToday : data.services
      for (const row of rows) row[kind === 'government' ? 'share' : 'value'] = 0
      if (kind === 'geology') {
        data.charts.displacement1 = [{ label: '11-01', value: 0 }, { label: '11-02', value: 1 }]
        data.charts.displacement2 = [{ label: '11-02', value: 2 }, { label: '11-03', value: 3 }]
        data.charts.displacement3 = []
      }
      const interception = '**/admin-api/work/screen-instances/' + fixtureId
      await page.route(interception, route => route.fulfill({ json: { code: 0, data: { id: fixtureId, product: kind + '-v1', name: 'QA chart fixture', dataKind: 'demo', lifecycle: 'draft', revision: 1, payload: data, actions: { update: false, publish: false, share: false, archive: false } } } }))
      await page.goto(origin + prefix + '/report/' + kind + '-screen?instance=' + fixtureId)
      await page.waitForFunction(kind => document.querySelector(kind === 'telecom' ? '.source-badge' : '.safety-data-badge')?.textContent.includes('v1'), kind)
      const result = await page.evaluate(() => {
        const charts = Array.from(document.querySelectorAll('.screen-chart')).map(el => {
          const app = document.querySelector('#app').__vue_app__
          let host = el.__vueParentComponent
          while (host && !host.setupState?.options && !host.props?.options) host = host.parent
          const option = host?.props?.options || host?.setupState?.options
          return { label: el.getAttribute('aria-label'), option, app: !!app }
        })
        return charts
      })
      const labels = { telecom: '家宽问题类型分布', fire: '火灾类型分布环图', geology: '预警等级分布环图', government: '民生服务分类占比' }
      let chart = result.find(c => c.label === labels[kind])
      // Vue's production build may hide component internals; inspect the actual ECharts instance.
      const actual = await page.evaluate(({ label }) => {
        const el = Array.from(document.querySelectorAll('.screen-chart')).find(el => el.getAttribute('aria-label') === label)
        return { hasCanvas: !!el?.querySelector('canvas'), id: el?.getAttribute('_echarts_instance_') }
      }, { label: labels[kind] })
      assert.ok(actual.hasCanvas && actual.id, 'Live ECharts instance for ' + kind)
      if (chart?.option) assert.equal(chart.option.series[0].stillShowZeroSum, false)
      await page.emulateMedia({ reducedMotion: 'reduce' })
      await page.evaluate(() => window.__img2codeFreeze?.())
      if (kind === 'geology') await page.waitForSelector('[data-scene-ready=true]')
      await page.screenshot({ path: path.join(folder, target + '-' + kind + '-zero-chart.png') })
      checks.push(kind + ': built chart renders zero fixture without exceptions')
      console.log('PASS', checks.at(-1))
      await page.unroute(interception)
    }
    assert.deepEqual(errors, [])
  } finally {
    fs.writeFileSync(path.join(folder, target + '-chart-render.json'), JSON.stringify({ origin, checks, errors, businessDataModified: false }, null, 2))
    await browser.close()
  }
})().catch(e => { console.error(e.stack); process.exitCode = 1 })
