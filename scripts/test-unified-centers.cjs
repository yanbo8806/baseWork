const{chromium}=require('../.runtime/qa/node_modules/playwright-core');const fs=require('fs')
;(async()=>{
const browser=await chromium.launch({channel:'msedge',headless:true}),page=await browser.newPage({viewport:{width:1440,height:1000}}),errors=[],checks=[]
page.on('pageerror',e=>errors.push(e.message));page.on('response',async r=>{if(r.url().includes('/admin-api/'))try{let b=await r.json();if(b.code)errors.push(r.url()+': '+b.msg)}catch{}})
const check=(n,c=true)=>{if(!c)throw Error(n);checks.push(n);console.log('PASS',n)}
await page.goto('http://localhost:8080');await page.locator('input[type=password]:visible').fill(JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin.password);await page.getByRole('button',{name:'登录',exact:true}).click();await page.getByText('已审核订单金额',{exact:true}).waitFor({timeout:45000})
const roots=await page.evaluate(()=>document.querySelector('#app').__vue_app__.config.globalProperties.$pinia._s.get('permission').routers.filter(r=>!r.meta?.hidden).map(r=>({path:r.path,title:r.meta?.title})))
check('one AI center and one IoT center',roots.filter(r=>['/ai1','/iot'].includes(r.path)).length===2&&!roots.some(r=>['/work-ai','/work-iot'].includes(r.path)))
for(const route of ['/work-ai','/work-iot-demo','/iot/work-iot-demo','/ai1/reports','/iot/device/device','/iot/product/product/detail/1','/iot/device/detail/1','/iot/device/detail/2','/iot/ota/operation/firmware/detail/1']){
 await page.goto('http://localhost:8080'+route,{waitUntil:'domcontentloaded'});await page.waitForTimeout(1400);check('route '+route,!(await page.locator('body').innerText()).includes('抱歉，您访问的页面不存在'));console.log('URL',page.url())
}
await page.goto('http://localhost:8080/iot/demo');await page.getByRole('button',{name:'运行演示',exact:true}).first().waitFor({timeout:15000});await page.getByRole('button',{name:'运行演示',exact:true}).first().click();await page.getByText('演示已触发，可查看规则、设备回执和告警',{exact:true}).waitFor();check('native scenario triggers from unified menu')
await page.goto('http://localhost:8080/iot/device/detail/25');await page.getByRole('tab',{name:'实时视频',exact:true}).waitFor({timeout:15000})
await page.waitForFunction(()=>{const v=document.querySelector('work-live-stream video');return v&&v.readyState>=2&&v.currentTime>0},null,{timeout:35000})
const before=await page.locator('work-live-stream video').evaluate(v=>({time:v.currentTime,frames:v.getVideoPlaybackQuality().totalVideoFrames,width:v.videoWidth}));await page.waitForTimeout(3000);const after=await page.locator('work-live-stream video').evaluate(v=>({time:v.currentTime,frames:v.getVideoPlaybackQuality().totalVideoFrames}));check('camera plays continuous live frames',after.time>before.time+1&&after.frames>before.frames+5&&before.width>0)
await page.screenshot({path:'.runtime/unified-camera-live.png',fullPage:true})
const routes=await page.evaluate(()=>document.querySelector('#app').__vue_app__.config.globalProperties.$router.getRoutes().filter(r=>/^(\/iot|\/ai1)/.test(r.path)).map(r=>({path:r.path,name:r.name})))
fs.writeFileSync('.runtime/unified-centers-verification.json',JSON.stringify({checks,errors,routes,video:{before,after}},null,2));check('no browser or API errors',errors.length===0);await browser.close()
})().catch(e=>{console.error(e.stack);process.exit(1)})
