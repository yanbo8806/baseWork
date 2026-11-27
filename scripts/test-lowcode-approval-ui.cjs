const {chromium}=require('../.runtime/qa/node_modules/playwright-core'),fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),context=await browser.newContext({viewport:{width:1520,height:1000}}),page=await context.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 try{
  const user=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json','utf8')).admin;
  await page.goto('http://localhost:8080/t/1/login');await page.locator('input[placeholder="请输入用户名"]:visible').fill(user.username);await page.locator('input[type=password]:visible').fill(user.password);await page.getByRole('button',{name:'登录',exact:true}).click();await page.waitForURL(u=>!u.pathname.endsWith('/login'));
  await page.goto('http://localhost:8080/t/1/form-studio/apps');
  await page.locator('.application-grid article').filter({has:page.getByRole('heading',{name:'服务申请与审核（演示）',exact:true})}).getByRole('button',{name:'查看结果',exact:true}).click();
  const approved=page.locator('.el-table__row').filter({has:page.getByText('已通过',{exact:true})}).first();
  await approved.waitFor();await page.waitForTimeout(600);
  const label=approved.getByText('已通过',{exact:true});assert.ok((await label.boundingBox()).width>20);
  await page.screenshot({path:'.runtime/lowcode-approval-results.png',fullPage:true});
  await approved.getByRole('button',{name:'查看审批',exact:true}).click();
  await page.waitForURL(u=>u.pathname.endsWith('/bpm/process-instance/detail'));
  await page.waitForFunction(()=>Array.from(document.querySelectorAll('input')).some(input=>input.value==='低代码联调演示'),null,{timeout:30000});
  await page.waitForTimeout(600);await page.screenshot({path:'.runtime/lowcode-native-approval.png',fullPage:true});
  assert.equal(errors.length,0);
  fs.writeFileSync('.runtime/lowcode-approval-ui-verification.json',JSON.stringify({checks:['approved status visible in collection results','results open actual native BPM process details with submitted business fields','no browser JavaScript exceptions'],errors},null,2));
  console.log('PASS collection result opens the real native BPM approval details');
 }catch(e){console.log('PAGE',page.url(),(await page.locator('body').innerText()).slice(-1800));await page.screenshot({path:'.runtime/lowcode-approval-ui-error.png',fullPage:true});throw e}finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)});
