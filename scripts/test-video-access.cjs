const fs=require('fs')
;(async()=>{
const account=JSON.parse(fs.readFileSync('.runtime/demo-accounts.json')).demo
const base='http://127.0.0.1:8080',headers={'Content-Type':'application/json','tenant-id':'1'}
async function api(path,data){const r=await fetch(base+'/admin-api'+path,{headers,method:data===undefined?'GET':'POST',body:data===undefined?undefined:JSON.stringify(data)});return await r.json()}
const login=await api('/system/auth/login',{username:account.username,password:account.password});headers.Authorization='Bearer '+login.data.accessToken
const request=async camera=>{const result=await api('/work/video/'+camera+'/stream-ticket',{});if(result.code)throw Error(result.msg);return result.data.url}
const checks=[];const check=(name,passed)=>{if(!passed)throw Error(name);checks.push(name);console.log('PASS',name)}
const denied=await api('/work/video/unassigned/stream-ticket',{});check('unassigned camera ticket denied',denied.code!==0)
const url=await request('demo_gate')
const frames=await new Promise((resolve,reject)=>{const socket=new WebSocket(base.replace('http:','ws:')+url);let count=0;const timer=setTimeout(()=>{socket.close();reject(Error('No live frames'))},15000);socket.onopen=()=>socket.send(JSON.stringify({type:'mse',value:'avc1.640029'}));socket.onmessage=e=>{if(typeof e.data!=='string'&&++count>=3){clearTimeout(timer);socket.close();resolve(count)}};socket.onerror=()=>{clearTimeout(timer);reject(Error('Live socket refused'))}})
check('ordinary authorized account receives MSE video',frames>=3)
const rejected=await new Promise(resolve=>{const socket=new WebSocket(base.replace('http:','ws:')+url);const timer=setTimeout(()=>{socket.close();resolve(false)},5000);socket.onopen=()=>{clearTimeout(timer);socket.close();resolve(false)};socket.onerror=()=>{clearTimeout(timer);resolve(true)}})
check('used playback ticket cannot be replayed',rejected)
const unsigned=await fetch(base+'/work-video/live/demo_gate');check('missing ticket rejected',unsigned.status===403)
const raw=await fetch(base+'/work-video/api/streams');check('stream administration is not exposed',raw.status===404)
const wrongCameraUrl=await request('demo_gate');const wrongCamera=await fetch(base+wrongCameraUrl.replace('/demo_gate?','/unassigned?'));check('ticket is bound to one camera',wrongCamera.status===403)
const crossOriginUrl=await request('demo_gate');const crossOrigin=await fetch(base+crossOriginUrl,{headers:{Origin:'https://unrelated.example.invalid'}});check('cross-origin playback rejected',crossOrigin.status===403)
const revokedUrl=await request('demo_gate');await api('/system/auth/logout',{});const revoked=await fetch(base+revokedUrl);check('logout invalidates unused playback ticket',revoked.status===403)
fs.writeFileSync('.runtime/video-access-checks.json',JSON.stringify(checks,null,2))
})().catch(e=>{console.error(e.stack);process.exit(1)})
