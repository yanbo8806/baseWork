// Traverse real, authorized menu routes. No business writes or external messages.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), path = require('node:path')
const origin = 'http://localhost:8080'
const log = '.runtime/project-page-review.json'
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
  const results = [], blockedWrites = [], sourceMissing = []
  await context.route('**/admin-api/**', route => {
    const request = route.request(), url = new URL(request.url())
    if (!['GET', 'HEAD'].includes(request.method()) && !url.pathname.startsWith('/admin-api/system/auth/')) {
      blockedWrites.push({ path: url.pathname, method: request.method() })
      return route.abort('blockedbyclient')
    }
    return route.continue()
  })
  try {
    const login = await context.newPage()
    const account = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
    await login.goto(origin + '/t/1/login')
    await login.locator('input[type=password]:visible').fill(account.password)
    await login.getByRole('button', { name: '登录', exact: true }).click()
    await login.getByText('已开通能力', { exact: true }).waitFor({ timeout: 35000 })
    const routes = await login.evaluate(() => document.querySelector('#app').__vue_app__.config.globalProperties.$router.getRoutes()
      .filter(r => r.meta.title && !r.meta.hidden && !r.redirect && !r.path.includes(':') && r.components)
      .map(r => ({ path: r.path, name: r.name, title: r.meta.title })))
    const menu = JSON.parse(fs.readFileSync('.runtime/demo-readiness-audit.json', 'utf8')).menus
    for (const route of routes) {
      const item = menu.find(m => m.route === route.path)
      if (item?.component) {
        const file = path.resolve('app/yudao-ui-admin-vue3/src/views', item.component.replace(/^\.\.\/views\//, '').replace(/^\//, ''))
        if (!fs.existsSync(file) && !fs.existsSync(file + '.vue') && !fs.existsSync(path.join(file, 'index.vue')) && !/^https?:/.test(item.component)) sourceMissing.push({ ...route, component: item.component })
      }
    }
    const selected = [...new Map(routes.map(r => [r.path, r])).values()]
      .filter(r => /^\/(ai1?|bpm|crm|erp|fms|hrm|im|infra|iot|mall|member|mes|mp|oa|pay|pms|report|system|work)/.test(r.path))
      .filter(r => !process.env.REVIEW_ROUTES || process.env.REVIEW_ROUTES.split(',').includes(r.path))
    fs.writeFileSync('.runtime/project-review-routes.json', JSON.stringify(selected, null, 2))
    console.log('Authorized route count:', selected.length)
    let cursor = 0
    const save = () => fs.writeFileSync(log, JSON.stringify({ expected: selected.length, complete: cursor >= selected.length && results.length === selected.length, results, sourceMissing, blockedWrites }, null, 2))
    async function worker() {
      const page = await context.newPage()
      let observed = [], current
      page.on('pageerror', error => observed.push({ type: 'browser', message: error.message }))
      page.on('response', async response => {
        const request = response.request(), url = new URL(response.url()), record = current
        if (!url.pathname.startsWith('/admin-api/')) return
        try {
          const body = await response.json()
          if (body.code && record === current) observed.push({ type: 'api', path: url.pathname, code: body.code, message: String(body.msg).slice(0, 200), method: request.method() })
        } catch {}
      })
      while (cursor < selected.length) {
        const route = selected[cursor++]; current = route; observed = []
        try {
          await page.goto(origin + '/t/1' + route.path, { timeout: 30000, waitUntil: 'domcontentloaded' })
          await page.waitForFunction(() => Boolean(document.querySelector('#app')?.__vue_app__), { timeout: 18000 })
          await page.waitForTimeout(route.path.startsWith('/report/') ? 3500 : 1000)
          const state = await page.evaluate(() => {
            const body = document.body.innerText
            const content = document.querySelector('main') || document.querySelector('.v-layout-content-scrollbar') || document.body
            return { missing: /抱歉，您访问的页面不存在|无法打开企业工作台/.test(body),
              textLength: content.innerText.length, heading: content.innerText.slice(0, 220),
              busy: [...content.querySelectorAll('.el-loading-mask')].some(el => getComputedStyle(el).display !== 'none') }
          })
          const result = { ...route, ...state, errors: observed.slice() }
          results.push(result)
          console.log(JSON.stringify({ route: route.path, errors: result.errors, missing: state.missing, busy: state.busy }))
        } catch (error) { results.push({ ...route, error: error.message.slice(0, 280), errors: observed.slice() }); console.log('FAILED', route.path, error.message.slice(0, 100)) }
        save()
      }
      await page.close()
    }
    await Promise.all([worker(), worker()])
    save()
    console.log('Finished:', results.length, 'issues:', results.filter(r => r.error || r.missing || r.errors.length).length)
  } finally { await browser.close() }
})().catch(error => { console.error(error.stack); process.exitCode = 1 })
