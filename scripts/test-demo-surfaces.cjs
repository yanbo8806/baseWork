// Read-only rehearsal of live employee, mobile and independent screen surfaces.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'),
  assert = require('node:assert/strict')
const origin = 'http://localhost:8080',
  account = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
const checks = [],
  errors = [],
  apiErrors = []
const check = (name, ok = true) => {
  assert.ok(ok, name)
  checks.push(name)
  console.log('PASS', name)
}
async function verify() {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 960 } }),
    page = await context.newPage()
  const watch = (page) => {
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('response', async (response) => {
      if (new URL(response.url()).pathname.startsWith('/admin-api/')) {
        const value = await response.json().catch(() => ({}))
        if (value.code) apiErrors.push({ path: new URL(response.url()).pathname, code: value.code })
      }
    })
  }
  watch(page)
  try {
    await page.goto(origin + '/t/1/login')
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL((url) => !url.pathname.endsWith('/login'), { timeout: 45000 })
    await page.goto(origin + '/t/1/ai1/overview')
    await page.locator('.expert-card').nth(8).waitFor()
    check(
      'live digital employee directory contains enabled experts and specialist workspaces',
      (await page.locator('.expert-card').count()) >= 10
    )
    const allCount = await page.locator('.expert-card').count()
    await page.getByRole('textbox', { name: '搜索数字员工' }).fill('制度')
    await page.waitForFunction((total) => {
      const cards = [...document.querySelectorAll('.expert-card')]
      return (
        cards.length > 0 &&
        cards.length < total &&
        cards.every((card) => card.textContent.includes('制度'))
      )
    }, allCount)
    check('live employee search narrows the directory')
    await page.getByRole('textbox', { name: '搜索数字员工' }).fill('')
    await page.screenshot({
      path: '.runtime/demo-employees-desktop-20261119.png',
      animations: 'disabled',
    })
    await page.setViewportSize({ width: 390, height: 844 })
    check(
      'employee directory fits a phone viewport',
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
    )
    await page.screenshot({
      path: '.runtime/demo-employees-mobile-20261119.png',
      animations: 'disabled',
    })
    await page
      .locator('.expert-card')
      .filter({ hasText: '制度问答专家' })
      .getByRole('button', { name: '开始会话', exact: true })
      .click()
    await page.getByRole('textbox', { name: '会话问题' }).waitFor()
    check('employee card enters an editable live conversation')
    const fallback = JSON.parse(
      fs.readFileSync('.runtime/local-demo-fallback-verification.json', 'utf8')
    )
    await page.goto(fallback.url)
    await page.getByText(fallback.answer, { exact: false }).first().waitFor({ timeout: 30000 })
    check('saved local model answer is available in the native conversation UI')
    await page.screenshot({
      path: '.runtime/demo-local-answer-20261119.png',
      fullPage: true,
      animations: 'disabled',
    })
    await page.setViewportSize({ width: 1672, height: 941 })
    const definitions = [
      {
        kind: 'telecom',
        file: '.runtime/telecom-screen/instance.json',
        root: '.telecom-screen',
        kpi: 'kpi-olt',
      },
      {
        kind: 'fire',
        file: '.runtime/safety-screens/saas-fire.json',
        root: '[data-testid=fire-v1-screen]',
        kpi: 'fire-kpi-sensors',
      },
      {
        kind: 'geology',
        file: '.runtime/safety-screens/saas-geology.json',
        root: '[data-testid=geology-v1-screen]',
        kpi: 'geology-kpi-onlineDevices',
      },
      {
        kind: 'government',
        file: '.runtime/government-screen/saas.json',
        root: '[data-testid=government-v1-screen]',
        kpi: 'government-kpi-todayCases',
      },
    ]
    for (const spec of definitions) {
      const receipt = JSON.parse(fs.readFileSync(spec.file, 'utf8'))
      await page.goto(receipt.url)
      await page.getByTestId(spec.kpi).waitFor({ timeout: 30000 })
      await page.waitForFunction((id) => {
        const el = document.querySelector('[data-testid=' + id + ']')
        return el && /[0-9]/.test(el.textContent)
      }, spec.kpi)
      check(spec.kind + ' screen renders its saved native KPI')
      check(
        spec.kind + ' screen fits 1672px',
        await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
      )
      if (spec.kind === 'geology')
        await page.waitForSelector('[data-scene-ready=true]', { timeout: 30000 })
      await page.screenshot({
        path: '.runtime/demo-screen-' + spec.kind + '-20261119.png',
        animations: 'disabled',
      })
      if (spec.kind === 'government') {
        await page.getByTestId('government-point-qindu').click()
        await page.getByRole('dialog', { name: '秦都区', exact: true }).waitFor()
        check('government district selection opens the stored records')
        await page.getByRole('button', { name: '关闭详情', exact: true }).click()
      }
      if (spec.kind === 'fire') {
        await page
          .locator('.fire-bottom-nav')
          .getByRole('button', { name: '风险预警', exact: true })
          .click()
        check(
          'fire risk filter hides normal points',
          (await page.locator('[data-point-id=normal-west]').count()) === 0
        )
      }
      if (spec.kind === 'geology') {
        await page.getByRole('checkbox', { name: '热力分布', exact: true }).uncheck()
        check(
          'geology map layer can be toggled',
          (await page.locator('[data-layer=heat]').count()) === 0
        )
      }
    }
    const mobile = await context.newPage()
    watch(mobile)
    await mobile.setViewportSize({ width: 390, height: 844 })
    await mobile.goto('http://localhost:8081/t/1/')
    await mobile.locator('input[type=password]').fill(account.password)
    await mobile
      .locator('uni-button')
      .filter({ hasText: /^登录$/ })
      .click()
    await mobile.getByText('快捷工作', { exact: true }).waitFor({ timeout: 30000 })
    check('mobile workbench authenticates against the real backend')
    await mobile.locator('uni-button').filter({ hasText: '客户与拜访' }).click()
    await mobile.locator('.customer-row').first().waitFor()
    check('mobile customer list reads native customer data')
    await mobile.locator('.customer-row').first().click()
    await mobile.getByText('新增拜访记录', { exact: true }).waitFor()
    check('mobile customer detail and follow-up entry load')
    await mobile.locator('.bottom-nav uni-button').filter({ hasText: '设备' }).click()
    await mobile.locator('.device').nth(24).waitFor()
    check(
      'mobile IoT workspace reads 25 native devices',
      (await mobile.locator('.device .status').count()) === 25
    )
    await mobile.locator('.bottom-nav uni-button').filter({ hasText: 'AI 助手' }).click()
    await mobile.locator('.native-agents .agent-grid uni-button').nth(5).waitFor()
    await mobile.getByText('发送给专家', { exact: true }).waitFor()
    check('mobile digital experts and conversation composer load')
    check(
      'mobile workbench fits 390px',
      await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)
    )
    await mobile.screenshot({
      path: '.runtime/demo-mobile-workbench-20261119.png',
      fullPage: true,
      animations: 'disabled',
    })
    assert.deepEqual(errors, [])
    assert.deepEqual(apiErrors, [])
    check('no browser or API errors on rehearsal surfaces')
  } finally {
    fs.writeFileSync(
      '.runtime/demo-surfaces-20261119.json',
      JSON.stringify({ checks, errors, apiErrors }, null, 2)
    )
    await browser.close()
  }
}
verify().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
