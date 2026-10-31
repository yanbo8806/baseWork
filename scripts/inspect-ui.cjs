const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('fs')
const path = require('path')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } })
  const errors = []
  page.on('pageerror', e => errors.push(e.message))
  const failed = []
  page.on('requestfailed', req => failed.push(req.url()))
  await page.goto('http://localhost:8080', { waitUntil: 'networkidle', timeout: 60000 })
  await page.screenshot({ path: path.resolve('.runtime/login.png'), fullPage: true })
  console.log('TITLE', await page.title())
  console.log('BODY', (await page.locator('body').innerText()).slice(0, 2500))
  console.log('INPUTS', await page.locator('input').evaluateAll(nodes => nodes.map(n => ({ placeholder:n.placeholder, type:n.type, value:n.type === 'password' ? '<hidden>' : n.value }))))
  console.log('ERRORS', errors)
  console.log('FAILED', failed.slice(0,10))
  await browser.close()
})().catch(e => { console.error(e.message); process.exit(1) })
