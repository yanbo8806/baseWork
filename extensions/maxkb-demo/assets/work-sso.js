/* Runs before the native SPA. SSO tokens are scoped to this tab, never shared via localStorage. */
(() => {
  if (sessionStorage.getItem('work-sso-active') !== '1') return;
  const savedHome=sessionStorage.getItem('work-sso-home');
  const homeLink=document.getElementById('work-platform-home');
  if(homeLink&&savedHome){try{const home=new URL(savedHome);if(['http:','https:'].includes(home.protocol)&&!home.username&&!home.password)homeLink.href=home.href}catch{}}
  if(location.pathname==='/work-sso/expired')return;
  const originalGet=Storage.prototype.getItem, originalSet=Storage.prototype.setItem, originalRemove=Storage.prototype.removeItem;
  Storage.prototype.getItem=function(key){return this===localStorage&&key==='token'?originalGet.call(sessionStorage,'work-sso-token'):originalGet.call(this,key)};
  Storage.prototype.setItem=function(key,value){
    if(this===localStorage&&key==='token'){
      // Native query-string token shortcuts cannot replace the authenticated tab identity.
      if(value===originalGet.call(sessionStorage,'work-sso-token'))return;
      return;
    }
    return originalSet.call(this,key,value);
  };
  Storage.prototype.removeItem=function(key){if(this===localStorage&&key==='token')return originalRemove.call(sessionStorage,'work-sso-token');return originalRemove.call(this,key)};
  let checking=false,leaving=false;
  const leave=()=>{if(leaving)return;leaving=true;originalRemove.call(sessionStorage,'work-sso-token');location.replace('/work-sso/expired')};
  const check=async()=>{
    if(checking||leaving)return;
    const token=originalGet.call(sessionStorage,'work-sso-token');if(!token){leave();return}
    checking=true;
    try{const response=await fetch('/work-sso/status',{headers:{Authorization:'Bearer '+token},cache:'no-store'});if(!response.ok)leave()}
    catch{leave()}finally{checking=false}
  };
  setInterval(check,15000);window.addEventListener('focus',check);
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)check()});
  new MutationObserver(()=>{if(location.pathname==='/admin/login')leave()}).observe(document.documentElement,{childList:true,subtree:true});
  check();
})();
