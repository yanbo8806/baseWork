const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs'), assert = require('node:assert/strict')
;(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({ viewport: { width: 1550, height: 1080 } })
  const page = await context.newPage(), errors = [], checks = [], inferenceRequests = []
  const check = (name, ok) => { assert.ok(ok, name); checks.push(name); console.log('PASS', name) }
  page.on('pageerror', e => errors.push(e.message))
  page.on('request', r => { if (r.method() === 'POST' && r.url().endsWith('/work/ocr/jobs')) inferenceRequests.push(r.url()) })
  try {
    await page.goto('http://localhost:8080/t/1/login')
    await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password)
    await page.getByRole('button', { name: '登录', exact: true }).click()
    await page.waitForURL(u => !u.pathname.endsWith('/login'), { timeout: 45000 })
    await page.goto('http://localhost:8080/t/1/ai1/ocr')
    await page.getByRole('heading', { name: '图片与资料整理', exact: true }).waitFor()
    const source = JSON.parse(fs.readFileSync('.runtime/ocr-excel-api.json', 'utf8'))
    const sampleName = source.mergedJobId ? 'merged-table.png' : 'purchase-table.png'
    await page.locator('.ocr-history>button').filter({ hasText: sampleName }).filter({ hasText: '已完成' }).first().click()
    await page.getByRole('button', { name: '导出 Excel', exact: true }).waitFor()
    check('completed tables have a distinct Excel export action', true)
    await page.getByRole('tab', { name: '表格 (1)', exact: true }).click()
    if (source.mergedJobId) {
      const merges = await page.locator('.table-result [rowspan],.table-result [colspan]').count()
      check('table preview displays row and column spans', merges === 5)
    }
    const request = page.waitForResponse(r => r.url().includes('/download/xlsx'))
    const download = page.waitForEvent('download')
    await page.getByRole('button', { name: '导出 Excel', exact: true }).click()
    const response = await request, file = await download
    await file.saveAs('.runtime/ocr-excel-qa/browser-export.xlsx')
    check('browser receives genuine XLSX with correct MIME', response.headers()['content-type'].startsWith('application/vnd.openxmlformats-officedocument.spreadsheetml.sheet') && fs.readFileSync('.runtime/ocr-excel-qa/browser-export.xlsx').subarray(0, 2).toString() === 'PK')
    check('download filename ends in .xlsx', file.suggestedFilename().endsWith('.xlsx'))
    await page.screenshot({ path: '.runtime/ocr-excel-export.png', fullPage: true, animations: 'disabled' })
    const csv = page.waitForEvent('download')
    await page.getByRole('button', { name: '下载 CSV 表格', exact: true }).click()
    check('existing CSV action remains usable', (await csv).suggestedFilename().endsWith('.csv'))
    // Failed exports must be shown, not downloaded as corrupt Excel files.
    let erroneousDownload = false
    const onDownload = () => { erroneousDownload = true }
    page.on('download', onDownload)
    await page.route('**/download/xlsx', route => route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ code: 400, msg: '合并范围无效（自动验收）' }) }))
    await page.getByRole('button', { name: '导出 Excel', exact: true }).click()
    await page.getByText('合并范围无效（自动验收）', { exact: true }).first().waitFor()
    await page.waitForTimeout(200)
    check('error JSON is not saved as a misleading .xlsx file', !erroneousDownload)
    page.off('download', onDownload); await page.unroute('**/download/xlsx')
    check('export never starts another OCR task', inferenceRequests.length === 0)
    check('no browser exceptions', errors.length === 0)
    fs.writeFileSync('.runtime/ocr-excel-ui.json', JSON.stringify({ checks, errors }, null, 2))
  } catch (e) { await page.screenshot({ path: '.runtime/ocr-excel-ui-error.png', fullPage: true }); console.error((await page.locator('body').innerText()).slice(-3500)); throw e }
  finally { await browser.close() }
})().catch(e => { console.error(e.stack); process.exit(1) })
