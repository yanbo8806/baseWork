const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('fs')
;(async()=>{
 const accounts=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json','utf8'))
 const base='http://localhost:8080/admin-api'
 async function api(path,token,data,method){const r=await fetch(base+path,{headers:{'Content-Type':'application/json','tenant-id':'1',...(token?{Authorization:'Bearer '+token}:{})},method:method||(data?'POST':'GET'),body:data?JSON.stringify(data):undefined});const d=await r.json();if(d.code!==0)throw Error(d.msg);return d.data}
 const login=await api('/system/auth/login',null,{username:accounts.admin.username,password:accounts.admin.password});const token=login.accessToken
 const original=await api('/work/brand/public',token);const presets=await api('/work/brand/presets',token);const other=presets.find(x=>x.id==='aurora')
 const browser=await chromium.launch({channel:'msedge',headless:true});const page=await browser.newPage({viewport:{width:390,height:844},storageState:'.runtime/h5-browser-session.json'})
 try{
  await page.goto('http://localhost:8081',{waitUntil:'networkidle'})
  await page.locator('.metrics').waitFor({timeout:20000})
  await api('/work/brand',token,{...other,revision:original.revision},'PUT')
  await page.waitForFunction(()=>document.title.includes('星河企业工作台'),null,{timeout:15000})
  if(!(await page.locator('.topbar').innerText()).includes('星河企业工作台'))throw Error('H5 title not synchronized')
  const color=await page.locator('.mobile-app').evaluate(el=>el.style.getPropertyValue('--primary'))
  if(color!=='#0d9488')throw Error('H5 theme not synchronized')
  console.log('PASS runtime branding synchronized to separate H5 origin')
  await page.screenshot({path:'.runtime/h5-alternate-brand.png',fullPage:true})
  await page.reload({waitUntil:'networkidle'});if(!(await page.title()).includes('星河企业工作台'))throw Error('H5 brand lost after refresh')
  console.log('PASS H5 brand survives refresh')
 }finally{
  const latest=await api('/work/brand/public',token);await api('/work/brand',token,{...original,revision:latest.revision},'PUT');await browser.close()
 }
})().catch(e=>{console.error(e.stack);process.exit(1)})
