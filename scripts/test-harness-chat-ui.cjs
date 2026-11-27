const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('fs'),assert=require('assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),page=await browser.newPage({viewport:{width:1500,height:1050}}),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 try{
  const user=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).demo
  const evidence=JSON.parse(fs.readFileSync('.runtime/harness-chat-verification.json'))
  const expert=JSON.parse(fs.readFileSync('.runtime/harness-expert.json'))
  await page.goto('http://localhost:8080/t/1/login')
  await page.locator('.login-form input').nth(1).fill(user.username)
  await page.locator('input[type=password]:visible').fill(user.password)
  await page.getByRole('button',{name:'登录',exact:true}).click()
  await page.getByText('已审核订单金额',{exact:true}).waitFor({timeout:35000})
  await page.goto('http://localhost:8080/t/1/ai1/session?agentId='+expert.id+'&id='+evidence.sessionId)
  const open=page.getByRole('button',{name:'查看研发任务进度与结果',exact:true})
  await open.waitFor({timeout:20000});await open.click()
  await page.getByText('6 / 6 通过',{exact:true}).waitFor({timeout:20000})
  assert.ok(page.url().includes('taskId='+evidence.taskId))
  console.log('PASS native chat tool result opens the exact authorized Harness task')
  await page.getByRole('button',{name:'确认验收通过',exact:true}).click()
  await page.locator('.task-detail .detail-heading').getByText('已验收',{exact:true}).waitFor({timeout:15000})
  console.log('PASS ordinary demo user accepts own actual repair through UI')
  await page.locator('.research-header').scrollIntoViewIfNeeded()
  await page.screenshot({path:'.runtime/harness-chat-delivery.png',fullPage:true})
  assert.equal(errors.length,0)
 }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)})
