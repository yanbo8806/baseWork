const {chromium}=require('../.runtime/qa/node_modules/playwright-core'),fs=require('node:fs'),assert=require('node:assert/strict');
(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true});const context=await browser.newContext({viewport:{width:1480,height:960}});const page=await context.newPage();try{
 const privateConfig=JSON.parse(fs.readFileSync('.runtime/maxkb/standalone-private.json','utf8'));
 await page.goto('http://localhost:8188/admin/');await page.locator('input[type=password]:visible').waitFor();
 await page.locator('input:visible').first().fill(privateConfig.username);await page.locator('input[type=password]:visible').fill(privateConfig.adminPassword);await page.getByRole('button',{name:'登录',exact:true}).click();
 await page.waitForURL(url=>!url.pathname.includes('login'),{timeout:30000});await page.goto('http://localhost:8188/admin/application');await page.getByText('企业制度与产品助手',{exact:true}).first().waitFor();
 assert.equal(await page.locator('.top-about:visible').count(),0);assert.equal(await page.getByRole('button',{name:'升级',exact:true}).count(),0);assert.equal(await page.getByRole('link',{name:'触发器',exact:true}).count(),1);
 await page.screenshot({path:'.runtime/maxkb/free-header.png',fullPage:true});
 await page.getByRole('link',{name:'触发器',exact:true}).click();await page.waitForURL(url=>url.pathname.replace(/\/$/,'')==='/admin/trigger');
 fs.writeFileSync('.runtime/maxkb/free-ui-verification.json',JSON.stringify({upgradeHidden:true,projectLinksHidden:true,triggerAccessible:true},null,2));console.log('PASS upgrade/project/help group removed; native trigger remains accessible')
}catch(e){console.log('PAGE',page.url(),(await page.locator('body').innerText()).slice(-900));throw e}finally{await browser.close()}})().catch(e=>{console.error(e.stack);process.exit(1)});
