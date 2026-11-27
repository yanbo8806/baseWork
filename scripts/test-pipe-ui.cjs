const fs=require('node:fs'),assert=require('node:assert/strict')
const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const folder='.runtime/pipe-erp',base='http://localhost:8190'
const admin=JSON.parse(fs.readFileSync(folder+'/instance/bootstrap-admin.json','utf8'))
const accounts=JSON.parse(fs.readFileSync(folder+'/qa-accounts.json','utf8'))
const installation=JSON.parse(fs.readFileSync(folder+'/instance/installation.json','utf8'))
assert.equal(installation.company,'管材ERP验收企业');assert.equal(installation.status,'ready');assert.equal(installation.port,8190)
assert.equal(accounts.purpose,'pipe-erp-qa')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),checks=[],errors=[]
 const context=await browser.newContext({viewport:{width:1440,height:1000}}),page=await context.newPage()
 page.setDefaultTimeout(20000)
 page.on('pageerror',e=>errors.push(e.message))
 page.on('response',async response=>{if(response.url().includes('/system/auth/')||response.url().includes('/work/pipe/')){try{const value=await response.json();if(value.code)console.error('API failure',new URL(response.url()).pathname,value.code,value.msg)}catch{}}})
 function check(name,ok=true){assert.ok(ok,name);checks.push(name);console.log('PASS',name)}
 const groupOf={'订单进度':'生产与质量','生产计划':'生产与质量','报产与质检':'生产与质量','来料质检':'生产与质量','培训考试':'人员与薪资','工资条':'人员与薪资','采购订单':'采购与库存','外购与在途':'采购与库存','备件库存':'采购与库存','数据交换':'采购与库存','设备任务':'设备管理'}
 async function goTab(name){if(!await page.locator('.pipe-nav').getByRole('button',{name,exact:true}).count()){await page.locator('.group-tabs').getByRole('button',{name:groupOf[name],exact:true}).click();await settled(page)}await page.locator('.pipe-nav').getByRole('button',{name,exact:true}).click();await settled(page)}
 async function settled(target){await target.waitForFunction(()=>document.querySelector('.pipe-shell')?.getAttribute('aria-busy')==='false');await target.waitForFunction(()=>!Array.from(document.querySelectorAll('.pipe-workbench .el-loading-mask')).some(e=>e.getClientRects().length));await target.waitForTimeout(400)}
 async function login(target,account){await target.goto(base+'/login');await target.locator('input[type=password]:visible').waitFor();await target.locator('input[placeholder*=用户名]:visible').fill(account.username);await target.locator('input[type=password]:visible').fill(account.password);await target.getByRole('button',{name:'登录',exact:true}).click();await target.waitForURL(url=>!url.pathname.endsWith('/login'),{timeout:60000});await target.goto(base+'/pipe/workbench');await target.getByTestId('pipe-workbench').waitFor({timeout:30000});await target.getByRole('heading',{name:'管材制造工作台',exact:true}).waitFor();await settled(target)}
 try{
  await login(page,admin)
  check('Independent installer exposes the real pipe module')
  await page.screenshot({path:folder+'/desktop-home.png',fullPage:true})
  for(const tab of ['订单进度','生产计划','报产与质检','培训考试','工资条','采购订单','外购与在途','来料质检','设备任务','备件库存','数据交换']){
   await goTab(tab)
   await page.getByTestId('pipe-table').waitFor();await page.waitForTimeout(250)
   check('Loaded '+tab,await page.locator('.page-error').count()===0)
  }
  await goTab('订单进度');await page.getByRole('button',{name:'新建订单',exact:true}).click();await page.getByRole('dialog').waitFor();await page.getByRole('dialog').getByRole('button',{name:'添加一行'}).click();check('Order form supports real editable line items',await page.getByRole('dialog').locator('.line-item').count()===1);await page.getByRole('dialog').getByRole('button',{name:'取消',exact:true}).click()
  await goTab('报产与质检');await settled(page);await page.screenshot({path:folder+'/production-list.png',fullPage:true})
  const mobile=await browser.newContext({viewport:{width:390,height:844},isMobile:true,hasTouch:true}),phone=await mobile.newPage();phone.on('pageerror',e=>errors.push(e.message));await login(phone,accounts.worker);await phone.goto(base+'/pipe/mobile');await phone.getByRole('heading',{name:'我的车间工作台',exact:true}).waitFor();await phone.getByRole('button',{name:'填报产量 选择任务，填写数量'}).waitFor();check('Worker mobile entry has role-specific actions',await phone.locator('.pipe-nav').getByRole('button',{name:'集成配置',exact:true}).count()===0)
  await settled(phone);await phone.screenshot({path:folder+'/mobile-home.png',fullPage:true});check('Mobile page has no horizontal document overflow',await phone.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+2))
  await phone.locator('.quick-cards').getByRole('button',{name:'培训考试 学习资料与在线答题'}).click();await settled(phone);await phone.getByTestId('pipe-table').waitFor();await phone.getByRole('button',{name:'查看 / 学习',exact:true}).first().click();await phone.locator('.course-content').waitFor();await settled(phone);check('Training material and quiz render on phone',await phone.locator('.question').count()>0);await phone.screenshot({path:folder+'/mobile-training.png',fullPage:true})
  const loginData=await (await fetch(base+'/admin-api/system/auth/login',{method:'POST',headers:{'Content-Type':'application/json','tenant-id':String(accounts.tenantId)},body:JSON.stringify({username:admin.username,password:admin.password})})).json()
  assert.equal(loginData.code,0)
  const leaveData=await (await fetch(base+'/admin-api/hrm/attendance/leave/page?pageNo=1&pageSize=10',{headers:{'Authorization':'Bearer '+loginData.data.accessToken,'tenant-id':String(accounts.tenantId)}})).json()
  assert.equal(leaveData.code,0);const leave=leaveData.data.list.find(r=>r.processInstanceId);assert.ok(leave,'A real leave approval exists')
  await page.goto(base+'/bpm/process-instance/detail?id='+encodeURIComponent(leave.processInstanceId));await page.locator('.leave-process-detail .el-descriptions').waitFor({timeout:30000});check('BPM approval page shows actual employee leave form',await page.locator('.leave-process-detail').innerText().then(t=>t.includes('请假事由')))
  await page.screenshot({path:folder+'/leave-approval.png',fullPage:true})
  check('No uncaught browser exceptions',errors.length===0)
  fs.writeFileSync(folder+'/ui-verification.json',JSON.stringify({version:installation.version,checks,errors,count:checks.length},null,2))
 }catch(e){await page.screenshot({path:folder+'/ui-failure.png',fullPage:true});console.error('Page URL:',page.url());console.error((await page.locator('body').innerText()).slice(0,2000));throw e}finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exit(1)})
