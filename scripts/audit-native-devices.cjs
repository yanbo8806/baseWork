const{chromium}=require('../.runtime/qa/node_modules/playwright-core');const fs=require('fs')
;(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true}),page=await browser.newPage({viewport:{width:1440,height:980}}),errors=[],checks=[]
page.on('pageerror',e=>errors.push(e.message));page.on('response',async r=>{if(r.url().includes('/admin-api/'))try{const d=await r.json();if(d.code)errors.push(r.url()+':'+d.msg)}catch{}})
const accounts=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json'));const check=(name,ok=true)=>{if(!ok)throw Error(name);checks.push(name);console.log('PASS',name)}
async function signIn(){await page.locator('input[type=password]:visible').fill(accounts.admin.password);await page.getByRole('button',{name:'登录',exact:true}).click();await page.getByText('已审核订单金额',{exact:true}).waitFor({timeout:45000})}
await page.goto('http://localhost:8080');await signIn()
const devices=JSON.parse(fs.readFileSync('.runtime/native-iot.json')).devices
for(const device of devices){
 await page.evaluate(id=>document.querySelector('#app').__vue_app__.config.globalProperties.$router.push({name:'IoTDeviceDetail',params:{id}}),device.id)
 await page.getByText(device.deviceName,{exact:true}).first().waitFor({timeout:15000})
 check('device '+device.id+' '+device.kind,!(await page.locator('body').innerText()).includes('抱歉，您访问的页面不存在'))
}
// Parent menus must resolve descendants through actual sidebar links.
await page.locator('.el-sub-menu__title').filter({hasText:'物联运营中心'}).click()
await page.getByRole('menuitem',{name:'演示场景',exact:true}).click();await page.waitForURL('**/iot/demo');await page.getByRole('button',{name:'运行演示',exact:true}).first().waitFor();check('sidebar demo link resolves native scenarios')
// Logout/login in the same SPA tab must preserve hidden native detail routes.
await page.evaluate(()=>[...document.querySelector('#app').__vue_app__.config.globalProperties.$pinia._s.values()].find(store=>typeof store.loginOut==='function').loginOut())
await page.evaluate(()=>document.querySelector('#app').__vue_app__.config.globalProperties.$router.push('/login?redirect=/index'))
await signIn();await page.evaluate(()=>document.querySelector('#app').__vue_app__.config.globalProperties.$router.push({name:'IoTDeviceDetail',params:{id:25}}));await page.getByRole('tab',{name:'实时视频',exact:true}).waitFor({timeout:15000});check('native camera detail survives same-tab relogin')
await page.screenshot({path:'.runtime/unified-device-after-login.png',fullPage:true})
check('device and menu audit has no API/browser errors',errors.length===0);fs.writeFileSync('.runtime/native-device-route-audit.json',JSON.stringify({checks,errors},null,2));await browser.close()
})().catch(e=>{console.error(e.stack);process.exit(1)})
