(() => {
  const style=document.createElement('style');
  style.textContent=':root{--el-color-primary:#176b61;--el-color-primary-light-3:#57988f;--el-color-primary-light-9:#edf6f3}.top-about{display:none!important}.work-trigger{font-size:13px;color:#176b61;text-decoration:none;padding:8px 12px}.work-demo-home{position:fixed;right:26px;bottom:18px;background:#fff;color:#176b61;border:1px solid #c6ddd8;padding:9px 16px;border-radius:22px;z-index:1999;font:13px system-ui;text-decoration:none;box-shadow:0 4px 15px #173e3014}';
  document.head.append(style);
  const prefix=location.pathname.startsWith('/chat')?'/chat':'/admin';
  const apply=()=>{
    if(document.title.includes('MaxKB'))document.title=document.title.replace(/MaxKB/g,'Work AI');
    document.querySelectorAll('img[src*="MaxKB-logo"],img[src*="logo-currentColor"]').forEach(el=>{el.src=prefix+'/work-demo/logo.svg';el.alt='Work AI';el.style.width='145px'});
    document.querySelectorAll('.top-about').forEach(el=>{const trigger=el.querySelector('button:has(svg[viewBox="0 0 18 18"])');if(trigger&&!el.parentElement.querySelector('.work-trigger')&&!location.pathname.includes('system')){const a=document.createElement('a');a.className='work-trigger';a.href='/admin/trigger';a.textContent='触发器';a.addEventListener('click',event=>{event.preventDefault();trigger.click()});el.after(a)}});
    if(!document.querySelector('.work-demo-home')){const a=document.createElement('a');a.className='work-demo-home';const unified=sessionStorage.getItem('work-sso-active')==='1';a.href=unified?'/work-sso/expired':'/work-demo/';if(unified){try{const home=new URL(sessionStorage.getItem('work-sso-home'));if(['http:','https:'].includes(home.protocol)&&!home.username&&!home.password)a.href=home.href}catch{}}a.textContent=unified?'Work 统一登录 · 返回平台':'Work AI · 应用工作台';document.body.append(a)}
  };
  let pending=false;new MutationObserver(()=>{if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;apply()})}}).observe(document.documentElement,{childList:true,subtree:true});apply();
})();
