const {chromium}=require('../.runtime/qa/node_modules/playwright-core');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const context=await browser.newContext({viewport:{width:1480,height:1000}}),page=await context.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 try{
  await page.goto('http://localhost:8188/work-demo/');
  await page.getByText('企业制度与产品助手',{exact:true}).waitFor();
  await page.screenshot({path:'.runtime/maxkb/standalone-home.png',fullPage:true});
  assert.equal(await page.locator('.card').count(),3);
  const app=await page.locator('.card').first().locator('a').first().getAttribute('href');
  await page.goto('http://localhost:8188'+app);
  await page.waitForTimeout(1800);
  fs.writeFileSync('.runtime/maxkb/chat-dom.txt',await page.locator('body').innerText());
  console.log('CHAT', (await page.locator('body').innerText()).slice(0,2400));
  await page.screenshot({path:'.runtime/maxkb/standalone-chat.png',fullPage:true});
  await page.goto('http://localhost:8188/admin/');
  await page.waitForTimeout(1000);
  fs.writeFileSync('.runtime/maxkb/admin-dom.txt',await page.locator('body').innerText());
  console.log('ADMIN', (await page.locator('body').innerText()).slice(0,2200));
  await page.screenshot({path:'.runtime/maxkb/standalone-admin.png',fullPage:true});
  fs.writeFileSync('.runtime/maxkb/ui-first-check.json',JSON.stringify({errors},null,2));
 }finally{await browser.close()}
})().catch(e=>{console.error(e.stack);process.exit(1)});
