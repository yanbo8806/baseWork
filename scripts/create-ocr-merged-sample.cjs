const { chromium } = require('../.runtime/qa/node_modules/playwright-core')
const fs = require('node:fs')
;(async () => {
  const directory = 'app/yudao-ui-admin-vue3/public/ocr-samples'
  fs.mkdirSync(directory, { recursive: true })
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  try {
    const page = await browser.newPage({ viewport: { width: 1120, height: 690 }, deviceScaleFactor: 1 })
    await page.setContent('<style>body{font-family:"Microsoft YaHei",sans-serif;margin:0;padding:44px;color:#152530;background:#fff}h1{font-size:34px;margin:0 0 20px}p{font-size:18px;color:#546770}table{border-collapse:collapse;width:100%;font-size:24px}td,th{border:2px solid #405763;padding:15px;text-align:center;vertical-align:middle}th{background:#edf4f1}small{display:block;margin-top:24px;color:#6b7a81;font-size:16px}</style><h1>部门采购汇总 · 合并单元格样例</h1><p>虚构演示数据，用于核对跨行、跨列表头与 Excel 导出。</p><table><tr><th rowspan="2">部门</th><th colspan="2">第一季度</th><th colspan="2">第二季度</th></tr><tr><th>数量</th><th>金额（元）</th><th>数量</th><th>金额（元）</th></tr><tr><td rowspan="2">销售部</td><td>2</td><td>478.00</td><td>3</td><td>297.00</td></tr><tr><td>5</td><td>395.00</td><td>10</td><td>1170.00</td></tr><tr><td colspan="4">原文合计（不重新计算）</td><td>2340.00</td></tr></table><small>合并区域：A1:A2、B1:C1、D1:E1、A3:A4、A5:D5。识别与导出后请逐项核对原图。</small>')
    await page.screenshot({ path: directory + '/merged-table.png', fullPage: true })
    console.log('Created synthetic merged-header sample, with five explicit merge regions.')
  } finally { await browser.close() }
})().catch(error => { console.error(error); process.exit(1) })
