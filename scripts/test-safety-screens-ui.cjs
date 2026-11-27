/** End-to-end screen workflows; edits only a newly created QA instance, then archives it. */
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const {chromium}=require('../.runtime/qa/node_modules/playwright-core')
const target=process.env.SAFETY_QA_TARGET||'standalone',origin=target==='saas'?'http://localhost:8080':'http://localhost:8180',tenant=target==='saas'?1:10001
const accounts=JSON.parse(fs.readFileSync(target==='saas'?'.runtime/demo-accounts.json':'.runtime/standalone/acceptance-account.json','utf8')),account=target==='saas'?accounts.admin:accounts
const prefix=target==='saas'?'/t/1':'',folder='.runtime/safety-screens/qa'
const results=[]
;(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true}),context=await browser.newContext({viewport:{width:1672,height:941}}),page=await context.newPage(),errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 const login=await(await context.request.post(origin+'/admin-api/system/auth/login',{headers:{'tenant-id':String(tenant)},data:{username:account.username,password:account.password}})).json();assert.equal(login.code,0)
 async function api(path,data,method='GET'){const r=await(await context.request.fetch(origin+'/admin-api'+path,{headers:{'tenant-id':String(tenant),Authorization:'Bearer '+login.data.accessToken},data,method})).json();return r}
 await page.goto(origin+prefix+'/login',{timeout:60000});await page.locator('input[type=password]:visible').waitFor();await page.locator('input[placeholder*=用户名]:visible').fill(account.username);await page.locator('input[type=password]:visible').fill(account.password);await page.getByRole('button',{name:'登录',exact:true}).click();await page.waitForURL(u=>!u.pathname.endsWith('/login'),{timeout:60000})
 try{
 for(const kind of ['fire','geology']){
  const product=kind+'-v1',receipt=JSON.parse(fs.readFileSync('.runtime/safety-screens/'+target+'-'+kind+'.json','utf8')),checks=[],businessCalls=[];let qaId
  const check=(name,ok=true)=>{assert.ok(ok,name);checks.push(name);console.log('PASS',target,kind,name)}
  try{
   const original=(await api('/work/screen-instances/'+receipt.id)).data
   await page.goto(origin+prefix+'/screen/instances?product='+product);await page.getByTestId('screen-management').waitFor();await page.getByTestId('screen-instance-table').getByRole('row').filter({hasText:receipt.id}).waitFor();check('Product-specific management lists its own independent demo')
   await page.getByTestId('screen-instance-table').getByRole('row').filter({hasText:receipt.id}).getByRole('button',{name:'预览',exact:true}).click()
   await page.getByTestId(product+'-screen').waitFor();await page.waitForFunction(()=>document.querySelector('.safety-data-badge')?.textContent.includes('v1'))
   const watch=request=>{const p=new URL(request.url()).pathname;if(['/work/dashboard','/iot/','/crm/','/erp/','/bpm/'].some(v=>p.startsWith('/admin-api'+v)))businessCalls.push(p)};page.on('request',watch)
   if(kind==='geology')await page.waitForSelector('[data-scene-ready=true]')
   check('Saved API values are displayed',await page.getByTestId(kind==='fire'?'fire-kpi-sensors':'geology-kpi-onlineDevices').innerText().then(t=>t.includes(kind==='fire'?'28,560':'1,842')))
   const point=page.locator('[data-point-id="'+(kind==='fire'?'fire-center':'monitor-1')+'"]');const pointBox=await point.boundingBox();assert.ok(pointBox);await page.mouse.click(pointBox.x+pointBox.width/2,pointBox.y+pointBox.height/2);await page.getByRole('dialog').filter({hasText:kind==='fire'?'秦都区':'1#监测点'}).waitFor();check('Selecting a data-backed point opens its real records');await page.getByRole('button',{name:'关闭详情',exact:true}).click()
   if(kind==='geology'){
    const heat=page.getByRole('checkbox',{name:'热力分布',exact:true});await heat.uncheck();check('Heat layer can be turned off',await page.locator('[data-layer=heat]').count()===0);await heat.check();await page.getByRole('button',{name:'放大地图',exact:true}).click();await page.getByRole('button',{name:'复位地图',exact:true}).click();await page.locator('.geo-deformation').getByRole('button',{name:'倾角',exact:true}).click();check('Alternate monitored series can be selected',(await page.locator('.geo-deformation .chart-unit').innerText()).includes('倾角'));await page.locator('.geo-deformation').getByRole('button',{name:'位移',exact:true}).click();
   }else{await page.locator('.fire-bottom-nav').getByRole('button',{name:'风险预警',exact:true}).click();check('Risk view filters normal map points',await page.locator('[data-point-id=normal-west]').count()===0);await page.locator('.fire-bottom-nav').getByRole('button',{name:'综合态势',exact:true}).click()}
   await page.getByRole('button',{name:'动效设置',exact:true}).click({force:true});const settings=page.getByRole('dialog',{name:'动效设置',exact:true});await settings.getByRole('checkbox',{name:'背景粒子',exact:true}).uncheck();await settings.getByRole('button',{name:'保存效果',exact:true}).click();check('Effects are configurable without changing data',await page.locator('.safety-particles').count()===0)
   await page.reload();await page.getByTestId(product+'-screen').waitFor();await page.waitForFunction(()=>document.querySelector('.safety-data-badge')?.textContent.includes('v1'));if(kind==='geology')await page.waitForSelector('[data-scene-ready=true]');check('Per-instance effects survive reload',await page.locator('.safety-particles').count()===0)
   await page.getByRole('button',{name:'动效设置',exact:true}).click({force:true});await page.getByRole('dialog',{name:'动效设置',exact:true}).getByRole('checkbox',{name:'背景粒子',exact:true}).check();await page.getByRole('button',{name:'保存效果',exact:true}).click()
   const hashes=[]
   for(let repeat=1;repeat<=2;repeat++){await page.evaluate(()=>window.__img2codeFreeze());await page.evaluate(()=>Promise.all(Array.from(document.images).map(img=>img.decode().catch(()=>{}))));const image=await page.screenshot({path:folder+'/'+target+'-'+kind+'-'+repeat+'.png'});hashes.push(crypto.createHash('sha256').update(image).digest('hex'))}
   check('Two frozen screenshots have identical pixels',hashes[0]===hashes[1])
   for(const size of [{width:1366,height:768},{width:1920,height:1080}]){await page.setViewportSize(size);await page.waitForTimeout(100);const box=await page.locator('.safety-stage').boundingBox();check('Fixed layout fits '+size.width+'×'+size.height,box.x>=-1&&box.y>=-1&&box.x+box.width<=size.width+1&&box.y+box.height<=size.height+1)}await page.setViewportSize({width:1672,height:941})
   page.off('request',watch);check('No base CRM/ERP/IoT business APIs used',businessCalls.length===0)
   await page.goto(origin+prefix+'/screen/instances?product='+product);await page.getByRole('button',{name:'创建独立大屏',exact:true}).click();const editor=page.getByRole('dialog').filter({hasText:'创建'+(kind==='fire'?'消防安全监测':'地质灾害监测')+'数据'});await editor.waitFor();await editor.getByRole('textbox',{name:'实例名称',exact:true}).fill('QA '+product+' UI '+Date.now());const metric=kind==='fire'?'sensors':'onlineDevices';await editor.getByTestId('safety-metric-'+metric).locator('input').fill('246');
   const created=page.waitForResponse(r=>r.request().method()==='POST'&&new URL(r.url()).pathname==='/admin-api/work/screen-instances');await editor.getByRole('button',{name:'保存独立数据',exact:true}).click();const saved=await(await created).json();assert.equal(saved.code,0,saved.msg);qaId=saved.data.id;check('Form creates a separate empty customer dataset with typed KPI',saved.data.payload.metrics[metric]===246&&saved.data.payload.events.length===0)
   const changed=structuredClone(original.payload);changed.metrics[metric]=247;const path='/work/screen-instances/'+qaId;const update=await api(path,{name:saved.data.name,dataKind:'demo',payload:changed,revision:1},'PUT');check('Typed point/event datasets can be saved through the API',update.code===0);check('Stale drafts are rejected',(await api(path,{name:saved.data.name,dataKind:'demo',payload:changed,revision:1},'PUT')).code===409)
   await page.goto(origin+prefix+'/report/'+kind+'-screen?instance='+qaId);await page.getByTestId(product+'-screen').waitFor();await page.waitForFunction(testid=>document.querySelector('[data-testid="'+testid+'"]')?.textContent.includes('247'),kind+'-kpi-'+metric);check('Reloaded dashboard reads the new relational KPI')
   check('Delivered demo is unchanged',JSON.stringify((await api('/work/screen-instances/'+receipt.id)).data.payload)===JSON.stringify(original.payload))
   const foreign=(await api('/work/screen-instances/'+qaId)).data;const headers={'tenant-id':String(tenant===1?10001:1),Authorization:'Bearer '+login.data.accessToken};const denied=await(await context.request.get(origin+'/admin-api/work/screen-instances/'+qaId,{headers})).json();check('Foreign tenant cannot access the saved instance',[400,401,403,404].includes(denied.code));
   results.push({product,checks,hashes,qaId,businessCalls})
  }finally{if(qaId){const value=(await api('/work/screen-instances/'+qaId)).data;assert.equal((await api('/work/screen-instances/'+qaId+'/lifecycle',{revision:value.revision,lifecycle:'archived'},'PUT')).code,0)}}
 }
 assert.deepEqual(errors,[]);console.log('PASS no browser exceptions')
 }finally{fs.writeFileSync(folder+'/'+target+'-ui.json',JSON.stringify({results,errors},null,2));await browser.close()}
})().catch(e=>{console.error(e.stack);process.exitCode=1})
