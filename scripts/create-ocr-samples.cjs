const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs')
;(async()=>{
 const root='app/yudao-ui-admin-vue3/public/ocr-samples';fs.mkdirSync(root,{recursive:true})
 const browser=await chromium.launch({channel:'msedge',headless:true}),page=await browser.newPage({viewport:{width:1040,height:760},deviceScaleFactor:1})
 const style='<style>*{box-sizing:border-box}body{font-family:"Microsoft YaHei",sans-serif;color:#20252b;background:#fff;margin:0;padding:48px;font-size:25px}h1{font-size:40px;margin:0 0 25px}p{line-height:1.7}table{border-collapse:collapse;width:100%;font-size:26px;margin:24px 0}td,th{border:2px solid #55616b;padding:16px;text-align:left}th{background:#eef2f4}small{font-size:18px;color:#7a838b}</style>'
 await page.setContent(style+'<h1>办公用品采购清单</h1><p>日期：2026年11月3日<br>项目：Work 本地 OCR 功能演示</p><table><tr><th>商品名称</th><th>数量</th><th>单价（元）</th><th>金额（元）</th></tr><tr><td>无线键盘</td><td>2</td><td>239.00</td><td>478.00</td></tr><tr><td>保温杯</td><td>3</td><td>99.00</td><td>297.00</td></tr><tr><td>手账本</td><td>5</td><td>79.00</td><td>395.00</td></tr><tr><td>合计</td><td>10</td><td>—</td><td>1170.00</td></tr></table><small>虚构样例，不是实际采购凭证。请将识别结果与原图逐项核对。</small>')
 await page.screenshot({path:root+'/purchase-table.png',fullPage:true})
 await page.setContent(style+'<h1>项目资料归档规范</h1><p>本文件是 Work 本地 OCR 演示样例，不是正式制度。</p><h2>一、归档范围</h2><p>每个项目应保留需求说明、会议纪要和验收记录。文件名称需注明项目、日期和版本。</p><h2>二、整理要求</h2><p>保留原始标题和阅读顺序，不补充原文没有的信息。涉及金额和日期时，应与原始资料核对。</p><h2>三、交付格式</h2><p>正文整理为 Markdown；表格单独导出为 CSV。识别不清楚的内容保留待核对标记。</p>')
 await page.screenshot({path:root+'/archive-guide.png',fullPage:true});await browser.close();console.log('Two synthetic OCR samples created with known ground truth.')
})().catch(e=>{console.error(e);process.exit(1)})
