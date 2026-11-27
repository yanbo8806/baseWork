/* Real non-localhost HTTP origins with local forwarding for the two public tunnel ports. */
const fs = require('node:fs')
const http = require('node:http')
const crypto = require('node:crypto')
const assert = require('node:assert/strict')
const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const origin = 'http://work-tunnel.test:39490'
const designerOrigin = 'http://work-tunnel.test:39502'
const checks = []
const check = (name, value = true) => { assert.ok(value, name); checks.push(name); console.log('PASS', name) }

async function forward(port, targetPort) {
  const server = http.createServer((req, res) => {
    const upstream = http.request({ hostname: '127.0.0.1', port: targetPort, path: req.url, method: req.method, headers: req.headers }, response => {
      res.writeHead(response.statusCode, response.headers)
      response.pipe(res)
    })
    upstream.on('error', () => { if (!res.headersSent) res.writeHead(502); res.end('Local test forwarding failed') })
    req.pipe(upstream)
  })
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(port, '127.0.0.1', resolve) })
  return server
}

;(async () => {
  const proxies = []
  let browser
  const errors = [], navigations = []
  try {
    proxies.push(await forward(39490, 8080))
    proxies.push(await forward(39502, 8189))
    browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--host-resolver-rules=MAP work-tunnel.test 127.0.0.1', '--no-proxy-server'] })
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 } })
    const page = await context.newPage()
    page.setDefaultTimeout(30000)
    const watch = p => {
      p.on('pageerror', e => errors.push(e.message))
      p.on('request', r => { if (r.isNavigationRequest()) navigations.push(r.url()) })
    }
    watch(page)
    const account = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json', 'utf8')).admin
    let login, postedChallenge, postedVerifier, handoffAction
    page.on('request', r => { if (r.url().endsWith('/ai-studio/designer-session')) postedChallenge = r.postDataJSON().challenge })
    page.on('response', async r => {
      if (r.url().endsWith('/system/auth/login')) { const value = await r.json(); if (value.code === 0) login = value.data }
      if (r.url().endsWith('/ai-studio/designer-session')) { const value = await r.json(); if (value.code === 0) handoffAction = value.data.action }
    })
    context.on('request', r => { if (r.url().endsWith('/work-sso/consume')) postedVerifier = new URLSearchParams(r.postData()).get('verifier') })
    await page.goto(origin + '/t/1/login')
    await page.locator('input[placeholder="请输入用户名"]:visible').fill(account.username)
    await page.locator('input[type=password]:visible').fill(account.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(u => !u.pathname.endsWith('/login'), { timeout: 45000 })
    await page.goto(origin + '/t/1/ai-studio/apps')
    const button = page.getByRole('button', { name: '可视化搭建 ↗', exact: true })
    await button.waitFor()
    const capabilities = await page.evaluate(() => ({ secure: isSecureContext, subtle: typeof crypto.subtle, random: typeof crypto.getRandomValues }))
    check('HTTP tunnel reproduces unavailable subtle.digest without browser overrides', !capabilities.secure && capabilities.subtle === 'undefined' && capabilities.random === 'function')
    const popupEvent = page.waitForEvent('popup')
    await button.click()
    const designer = await popupEvent
    watch(designer)
    await designer.waitForURL(u => u.origin === designerOrigin && u.pathname === '/admin/application', { timeout: 45000 })
    await designer.getByText('企业制度与产品助手', { exact: true }).first().waitFor()
    check('One click signs in through 39490 to 39502 with the same platform account', await designer.locator('input[type=password]:visible').count() === 0)
    check('HTTP fallback preserves random verifier and SHA-256 challenge', /^[a-f0-9]{64}$/.test(postedVerifier) && crypto.createHash('sha256').update(postedVerifier).digest('hex') === postedChallenge)
    check('Server returns the tunneled designer destination', handoffAction === designerOrigin + '/work-sso/consume')
    const user = await designer.evaluate(async () => (await (await fetch('/admin/api/user/profile', { headers: { Authorization: 'Bearer ' + sessionStorage.getItem('work-sso-token') } })).json()).data)
    check('Designer has the platform identity and no global administrator role', user.username === 'work_1_1' && user.source === 'WORK_SSO' && !user.role.includes('ADMIN'))
    await designer.goto(designerOrigin + '/admin/tool')
    await designer.getByText('采购需求结构化', { exact: true }).first().waitFor()
    check('Native tools page works through mapped port 39502')
    const back = designer.locator('.work-demo-home')
    await back.waitFor()
    check('Return-to-platform link keeps the mapped Work origin', await back.getAttribute('href') === origin + '/t/1/ai-studio/apps')
    await designer.screenshot({ path: '.runtime/maxkb/http-tunnel-tools.png', fullPage: true })
    const manifest = JSON.parse(fs.readFileSync('.runtime/maxkb/gallery-integrated.json', 'utf8'))
    await designer.goto(designerOrigin + manifest.apps[0].designUrl)
    await designer.getByText('采购校验', { exact: true }).first().waitFor()
    check('Native visual workflow loads over the tunneled origin')
    const logout = await context.request.post('http://127.0.0.1:8080/admin-api/system/auth/logout', { headers: { Authorization: 'Bearer ' + login.accessToken, 'tenant-id': '1' } })
    assert.equal((await logout.json()).code, 0)
    const denied = await designer.evaluate(async () => (await fetch('/admin/api/user/profile', { headers: { Authorization: 'Bearer ' + sessionStorage.getItem('work-sso-token') } })).status)
    check('Platform logout revokes tunneled designer APIs immediately', denied === 401)
    await designer.evaluate(() => window.dispatchEvent(new Event('focus'))).catch(e => {
      if (!e.message.includes('Execution context was destroyed')) throw e
    })
    await designer.waitForURL(u => u.pathname === '/work-sso/expired')
    const expiredLink = designer.getByRole('link', { name: '返回 AI 应用工作台' })
    await expiredLink.waitFor()
    check('Expired session returns to mapped port 39490', await expiredLink.getAttribute('href') === origin + '/t/1/ai-studio/apps')
    await expiredLink.click()
    await designer.waitForURL(u => u.origin === origin && u.pathname.endsWith('/login'))
    check('Tunneled return link actually reaches the Work login page')
    check('Credentials never appear in navigation URLs', navigations.every(url => !/[?&](?:code|token|verifier|accessToken|refreshToken)=/.test(url)))
    check('No uncaught JavaScript errors', errors.length === 0)
    fs.writeFileSync('.runtime/maxkb/http-tunnel-sso-verification.json', JSON.stringify({ at: new Date().toISOString(), origin, designerOrigin, mode: 'real HTTP browser origins forwarded locally; public tunnel not contacted', capabilities, checks, errors }, null, 2))
  } finally {
    if (browser) await browser.close()
    for (const proxy of proxies) { proxy.closeAllConnections(); await new Promise(resolve => proxy.close(resolve)) }
  }
})().catch(e => { console.error(e.stack); process.exitCode = 1 })
