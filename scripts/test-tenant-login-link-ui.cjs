// Isolated browser clipboard fixtures; never overwrite the user's clipboard or tenant data.
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')

;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1500, height: 1000 } })
  const page = await context.newPage(), errors = [], writes = [], checks = []
  const origin = 'http://localhost:8080', tenantId = 164
  const expected = origin + '/t/' + tenantId + '/login'
  const scenarios = [
    { name: 'native', modern: 'success', legacy: 'throw', manual: false },
    { name: 'missing', modern: 'missing', legacy: 'success', manual: false },
    { name: 'denied', modern: 'denied', legacy: 'success', manual: false },
    { name: 'manual', modern: 'missing', legacy: 'false', manual: true },
    { name: 'blocked', modern: 'denied', legacy: 'throw', manual: true }
  ].filter(s => !process.env.TENANT_CLIPBOARD_CASE || s.name === process.env.TENANT_CLIPBOARD_CASE)
  context.on('page', p => p.on('pageerror', error => errors.push(error.message)))
  page.on('pageerror', error => errors.push(error.message))
  if (process.env.WORK_UI_BUILD_DIR) {
    const build = path.resolve(process.env.WORK_UI_BUILD_DIR)
    await context.route(origin + '/**', route => {
      const request = route.request(), pathname = new URL(request.url()).pathname
      const relative = request.isNavigationRequest() ? 'index.html' : pathname.slice(1)
      const file = path.resolve(build, relative)
      if (file.startsWith(build + path.sep) && fs.existsSync(file) && fs.statSync(file).isFile()) {
        return route.fulfill({ path: file })
      }
      return route.continue()
    })
  }
  await context.route('**/admin-api/**', route => {
    const request = route.request(), path = new URL(request.url()).pathname
    if (!['GET', 'HEAD'].includes(request.method()) && !path.startsWith('/admin-api/system/auth/')) {
      writes.push(path); return route.abort('blockedbyclient')
    }
    return route.continue()
  })
  const check = (name, ok = true) => {
    assert.ok(ok, name); checks.push(name); console.log('PASS', name)
  }
  async function fixture(scenario) {
    await page.evaluate(({ modern, legacy }) => {
      const probe = window.__tenantClipboard = { modern: [], legacy: [] }
      Object.defineProperty(navigator, 'clipboard', { configurable: true, value: modern === 'missing' ? undefined : {
        async writeText(value) {
          probe.modern.push(value)
          if (modern === 'denied') throw new DOMException('Clipboard denied', 'NotAllowedError')
        }
      } })
      document.execCommand = command => {
        const active = document.activeElement
        probe.legacy.push({ command, value: active.value, start: active.selectionStart, end: active.selectionEnd })
        if (legacy === 'throw') throw new DOMException('Legacy copy denied', 'NotAllowedError')
        return legacy === 'success'
      }
    }, scenario)
  }
  try {
    const account = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
    await page.goto(origin + '/t/1/login')
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(url => !url.pathname.endsWith('/login'), { timeout: 35000 })
    for (const entry of ['list', 'brand']) {
      for (const scenario of scenarios) {
        await page.goto(origin + '/t/1/' + (entry === 'list' ? 'system/tenant/list' : 'system/work-brand?tenantId=' + tenantId))
        const button = entry === 'list'
          ? page.locator('.el-table__row').filter({ has: page.getByRole('cell', { name: String(tenantId), exact: true }) }).getByRole('button', { name: '登录链接', exact: true })
          : page.getByRole('button', { name: '复制租户登录链接', exact: true })
        await button.waitFor({ timeout: 20000 })
        await fixture(scenario)
        await button.click()
        if (scenario.manual) {
          const dialog = page.getByRole('dialog', { name: '租户登录链接', exact: true })
          await dialog.waitFor({ timeout: 6000 })
          const input = dialog.getByRole('textbox', { name: '租户登录链接', exact: true })
          assert.equal(await input.inputValue(), expected)
          assert.equal(await input.evaluate(el => el.readOnly), true)
          await input.click()
          assert.equal(await input.evaluate(el => el.value.slice(el.selectionStart, el.selectionEnd)), expected)
          assert.equal(await dialog.getByRole('link', { name: '打开登录页', exact: true }).getAttribute('href'), expected)
          assert.equal(await page.locator('.el-message--success').count(), 0)
          if (entry === 'list' && scenario.name === 'manual') {
            await page.screenshot({ path: '.runtime/tenant-login-link-fallback.png', fullPage: true, animations: 'disabled' })
            const popupPromise = context.waitForEvent('page')
            await dialog.getByRole('link', { name: '打开登录页', exact: true }).click()
            const popup = await popupPromise
            await popup.locator('input[type=password]:visible').waitFor({ timeout: 20000 })
            assert.equal(new URL(popup.url()).pathname, '/t/' + tenantId + '/login')
            assert.equal(await popup.evaluate(() => window.opener === null), true)
            await popup.close()
            check('manual link opens the selected tenant login in a separate safe tab')
          }
          if (scenario.name === 'blocked') await page.keyboard.press('Escape')
          else await dialog.getByRole('button', { name: '关闭', exact: true }).click()
          await dialog.waitFor({ state: 'hidden' })
        } else {
          await page.locator('.el-message--success').filter({ hasText: '租户登录链接已复制' }).waitFor({ timeout: 6000 })
          assert.equal(await page.getByRole('dialog', { name: '租户登录链接', exact: true }).count(), 0)
        }
        const probe = await page.evaluate(() => window.__tenantClipboard)
        assert.deepEqual(probe.modern, scenario.modern === 'missing' ? [] : [expected])
        assert.equal(probe.legacy.length, scenario.modern === 'success' ? 0 : 1)
        if (probe.legacy.length) assert.deepEqual(probe.legacy[0], { command: 'copy', value: expected, start: 0, end: expected.length })
        assert.equal(await page.locator('[data-clipboard-fallback]').count(), 0)
        assert.equal(new URL(page.url()).pathname, entry === 'list' ? '/t/1/system/tenant/list' : '/t/1/system/work-brand')
        check(entry + ': ' + scenario.name + ' clipboard handling')
      }
    }
    check('no uncaught errors, cancellation rejections or tenant writes', errors.length === 0 && writes.length === 0)
    fs.writeFileSync('.runtime/tenant-login-link-ui.json', JSON.stringify({ checks, errors, writes }, null, 2))
  } catch (error) {
    await page.screenshot({ path: '.runtime/tenant-login-link-error.png', fullPage: true, animations: 'disabled' }).catch(() => {})
    console.error(JSON.stringify({ errors, writes }))
    throw error
  } finally { await browser.close() }
})().catch(error => { console.error(error.stack); process.exitCode = 1 })
