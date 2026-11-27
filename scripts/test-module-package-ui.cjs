const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const fs=require('node:fs'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),page=await browser.newPage({viewport:{width:1450,height:1050}}),checks=[],errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const account=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).admin
 const headers={'Content-Type':'application/json','tenant-id':'1'}
 const req=await page.request.post('http://localhost:8080/admin-api/system/auth/login',{headers,data:{username:account.username,password:account.password}})
 const login=await req.json();headers.Authorization='Bearer '+login.data.accessToken
 const api=async(path,data,method)=>{const r=await page.request.fetch('http://localhost:8080/admin-api'+path,{headers,method:method||(data?'POST':'GET'),data});const d=await r.json();if(d.code)throw Error(d.msg);return d.data}
 let created
 try{
  await page.goto('http://localhost:8080/t/1/login');await page.locator('input[type=password]:visible').fill(account.password);await page.getByRole('button',{name:'登录',exact:true}).click();await page.getByText('已开通能力',{exact:true}).waitFor({timeout:35000})
  await page.goto('http://localhost:8080/t/1/system/tenant/package');await page.getByRole('button',{name:'新增',exact:true}).click()
  const dialog=page.getByRole('dialog'),name='套餐配置验收-'+Date.now()
  await dialog.getByPlaceholder('请输入套餐名').fill(name)
  await dialog.getByRole('button',{name:'A 企业 · 商城套餐',exact:true}).waitFor({timeout:15000})
  const planResponse=page.waitForResponse(r=>r.url().endsWith('/work/modules/plan'))
  await dialog.getByRole('button',{name:'A 企业 · 商城套餐',exact:true}).click()
  const plan=(await(await planResponse).json()).data
  await dialog.getByText('自动包含：会员中心、支付管理',{exact:true}).waitFor()
  const savedResponse=page.waitForResponse(r=>r.url().includes('/system/tenant-package/create')&&r.request().method()==='POST')
  await dialog.getByRole('button',{name:'确 定',exact:true}).click()
  const saved=await(await savedResponse).json();assert.equal(saved.code,0,saved.msg);created=saved.data
  const stored=await api('/system/tenant-package/get?id='+created)
  assert.deepEqual([...stored.menuIds].sort((a,b)=>a-b),[...plan.menuIds].sort((a,b)=>a-b));checks.push('module selection saves the planned menu set without selecting extra siblings')
  const sensitive=[129,181,182,933000,2,930000,791,207]
  assert.ok(sensitive.every(id=>!stored.menuIds.includes(id)));checks.push('mall preset excludes platform tenant management and unrelated modules')
  await dialog.waitFor({state:'hidden'})
  await page.getByPlaceholder('请输入套餐名').first().fill(name);await page.getByRole('button',{name:'搜索',exact:true}).click();await page.locator('.el-table__row').filter({hasText:name}).getByRole('button',{name:'修改',exact:true}).click()
  await dialog.getByPlaceholder('请输入套餐名').waitFor()
  await page.waitForFunction(expected => [...document.querySelectorAll('.el-dialog input')].some(input => input.value === expected), name)
  await dialog.locator('.el-loading-mask').waitFor({state:'hidden'})
  const update=page.waitForResponse(r=>r.url().includes('/system/tenant-package/update')&&r.request().method()==='PUT')
  await dialog.getByRole('button',{name:'确 定',exact:true}).click();assert.equal((await(await update).json()).code,0)
  const reloaded=await api('/system/tenant-package/get?id='+created)
  assert.deepEqual([...reloaded.menuIds].sort((a,b)=>a-b),[...stored.menuIds].sort((a,b)=>a-b));checks.push('editing a package without changes preserves its exact scope')
  assert.equal(errors.length,0)
  fs.writeFileSync('.runtime/module-package-ui.json',JSON.stringify({checks,errors},null,2));console.log('PASS',checks.join('; '))
 }finally{
  if(created)await api('/system/tenant-package/delete?id='+created,undefined,'DELETE')
  await browser.close()
 }
})().catch(e=>{console.error(e.stack);process.exit(1)})
