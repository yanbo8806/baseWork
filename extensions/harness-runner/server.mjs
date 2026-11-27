import http from 'node:http'
import {randomUUID,randomBytes,timingSafeEqual,createHash} from 'node:crypto'
import {spawn,execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {mkdir,readFile,writeFile,cp,chmod,chown,lstat,readdir,realpath,open} from 'node:fs/promises'
import {constants} from 'node:fs'
import {join} from 'node:path'
import {Readable} from 'node:stream'
import {Store} from './store.mjs'
import {scenarios,workspaces} from './scenarios.mjs'
import {normalizeTaskRequest,sameTaskRequest} from './task-request.mjs'
import {testOutcome} from './verification.mjs'
import {Engine,latestAssignment,ticketStage} from './dist/core/index.mjs'

const exec=promisify(execFile),state=process.env.WORK_HARNESS_STATE||'/state',port=Number(process.env.PORT||8010)
const token=process.env.WORK_HARNESS_TOKEN||'',model=process.env.WORK_DSH_MODEL||'deepseek-v4-flash'
const modelURL=process.env.WORK_DSH_MODEL_URL||'',modelKey=process.env.WORK_DSH_MODEL_TOKEN||''
if(token.length<24)throw Error('WORK_HARNESS_TOKEN missing')
await mkdir(state,{recursive:true,mode:0o711});await chmod(state,0o711)
await mkdir(join(state,'work'),{recursive:true,mode:0o711});await chmod(join(state,'work'),0o711)
const store=new Store(join(state,'control','tasks.sqlite')),engines=new Map(),running=new Map(),proxyTokens=new Map()
let scheduling=false,stopping=false,activeId=null
const stamp=()=>new Date().toISOString()
const equal=(a,b)=>{const x=Buffer.from(a||''),y=Buffer.from(b||'');return x.length===y.length&&timingSafeEqual(x,y)}
const hash=s=>createHash('sha256').update(s).digest('hex')
function scrub(value,max=18000){let s=typeof value==='string'?value:JSON.stringify(value);for(const key of [token,modelKey,...proxyTokens.keys()])if(key)s=s.split(key).join('[已隐藏]');return s.replace(/Bearer [a-zA-Z0-9._~+\/-]+/gi,'Bearer [已隐藏]').slice(0,max)}
function emit(id,type,message,data){let safe;if(data){const text=scrub(data);try{safe=JSON.parse(text)}catch{safe={preview:text,truncated:true}}}store.event(id,{at:stamp(),type,message:scrub(message,4000),...(data?{data:safe}:{})})}
function save(run){const old=store.run(run.id);if(old&&['stopping','stopped'].includes(old.status)&&!['stopping','stopped','failed'].includes(run.status)){run.status=old.status}run.updatedAt=stamp();store.save(run)}
function fail(message,status=400){const e=Error(message);e.status=status;throw e}
function identity(req){const tenant=Number(req.headers['x-work-tenant']),user=Number(req.headers['x-work-user']);if(!Number.isSafeInteger(tenant)||tenant<=0||!Number.isSafeInteger(user)||user<=0)fail('请求身份无效',403);return {tenantId:tenant,userId:user}}
function owned(id,who){const r=store.run(id);if(!r||r.tenantId!==who.tenantId||r.userId!==who.userId)fail('任务不存在或不在当前账号范围内',404);return r}
function engineFor(run){
  if(engines.has(run.id))return engines.get(run.id)
  const repo=store.repository(run.id)
  const engine=new Engine({repo,scope:{scope:t=>t.source==='work'&&t.meta.tenantId===run.tenantId?{listened:true,observed:false}:{listened:false,reason:'租户不匹配'}},
    policy:()=>({version:'work-explicit-demo-v1',paused:false,evalTimeoutMs:60000,
      gate:t=>t.human&&t.actor.id===String(run.userId)?{admissible:true,strength:'explicit',basis:{via:'addressed',addressed:'direct'}}:{admissible:false,reason:'非当前用户请求'},
      revalidate:mandate=>mandate.actor.id===String(run.userId),admitsInferred:()=>false}),
    assessor:{request:()=>{}},executor:{start:()=>{},deliver:()=>{},stop:()=>{}},
    outbox:{send:m=>emit(run.id,'notice',m.text),status:()=>undefined,withdraw:()=>{}},
    emit:e=>emit(run.id,'engine',({ 'ticket.created':'Superagent 已创建任务','assignment.started':'Superagent 已派发执行','ticket.ended':'Superagent 已结束任务' })[e.type]||e.type,{event:e.type})})
  engines.set(run.id,{engine,repo});return {engine,repo}
}
function view(run,detail=false){const {repo}=engineFor(run);const ticket=run.ticketId?repo.tickets.get(run.ticketId):null;return {...run,workspace:undefined,uid:undefined,requestKey:undefined,
  engine:ticket?{ticketId:ticket.id,stage:ticketStage(ticket),assignmentId:latestAssignment(ticket)?.id,outcome:ticket.ended?.outcome}:null,
  ...(detail?{events:store.events(run.id)}:{before:undefined,after:undefined,files:undefined,diff:undefined,baseline:undefined,verification:undefined})}}
async function jsonBody(req,max=70000){const chunks=[];let size=0;for await(const chunk of req){size+=chunk.length;if(size>max)fail('请求过大',413);chunks.push(chunk)}try{return size?JSON.parse(Buffer.concat(chunks).toString('utf8')):{}}catch{fail('请求不是有效 JSON')}}
const reply=(res,status,data)=>{res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'});res.end(JSON.stringify(data))}

async function create(who,body){
  const request=normalizeTaskRequest(body),scenario=workspaces.find(s=>s.id===request.scenarioId)
  const existing=store.runs().find(r=>r.tenantId===who.tenantId&&r.userId===who.userId&&r.requestKey===request.requestKey);if(existing){if(!sameTaskRequest(existing,request))fail('该提交标识已用于不同任务内容，请重新提交',409);return view(existing,true)}
  const own=store.runs().filter(r=>r.tenantId===who.tenantId&&r.userId===who.userId)
  if(own.filter(r=>['queued','running','verifying','stopping'].includes(r.status)).length>=2)fail('已有两个任务在执行，请等待或停止后再试',409)
  const uid=21000+Number(store.db.prepare('SELECT COALESCE(MAX(rowid),0)+1 AS n FROM runs').get().n)
  const run={id:randomUUID(),...who,...request,status:'queued',createdAt:stamp(),updatedAt:stamp(),model,provider:'DeepSeek Harness',uid,round:1,toolCalls:0,github:{configured:false,published:false}}
  store.save(run)
  const {engine}=engineFor(run),trigger={id:run.id+':request',source:'work',threads:[{source:'work',id:run.id}],actor:{source:'work',id:String(run.userId)},human:true,addressed:'direct',at:stamp(),text:run.prompt,meta:{tenantId:run.tenantId},channel:{source:'work',thread:run.id,address:{tenant:String(run.tenantId),user:String(run.userId)}}}
  engine.receive(trigger)
  const decision=engine.decide(trigger.id,{kind:'accept',title:run.title,scope:scenario.workspaceName+'，仅修改 '+scenario.editableFiles.join('、')+'，生成可审阅交付',reason:'用户从工作台明确提交',acknowledgement:'已收到任务，将按需求开发并运行测试。'})
  run.ticketId=decision.ticketId
  // A local review is a genuine Work thread, not a fabricated GitHub pull request.
  engine.bindThread(run.ticketId,{source:'work',id:run.id+':review'},true)
  save(run);emit(run.id,'queued','任务已派发给研发协作专家，使用独立工作目录',{title:run.title,workspace:run.workspaceName});void pump();return view(run,true)
}
async function secureTree(path,uid){const stat=await lstat(path);if(stat.isSymbolicLink())throw Error('工作目录不允许符号链接');await chown(path,uid,uid);await chmod(path,stat.isDirectory()?0o700:0o600);if(stat.isDirectory())for(const name of await readdir(path))await secureTree(join(path,name),uid)}
async function prepare(run,scenario){
  const base=join(state,'work',run.id),workspace=join(base,'repo');await mkdir(base,{mode:0o700});await chown(base,run.uid,run.uid)
  await cp('/app/scenarios/'+scenario.id,workspace,{recursive:true});await secureTree(workspace,run.uid)
  await mkdir(join(base,'home'),{mode:0o700});await chown(join(base,'home'),run.uid,run.uid)
  await mkdir(join(base,'home','tmp'),{mode:0o700});await chown(join(base,'home','tmp'),run.uid,run.uid)
  await mkdir(join(base,'verify'),{mode:0o700});await chown(join(base,'verify'),run.uid,run.uid)
  run.workspace=workspace
  const tracked=[...new Set([...scenario.editableFiles,scenario.testFile,'README.md','package.json'])]
  for(const args of [['init','-q'],['-c','core.hooksPath=/dev/null','add','--',...tracked],['-c','core.hooksPath=/dev/null','-c','user.name=Work Demo','-c','user.email=demo@example.invalid','commit','-qm','Initial task workspace']]){const result=await userCommand(run,'git',args);if(result.code!==0)throw Error('工作区初始化失败：'+result.text)}
  run.before=await readFile(join(workspace,scenario.file),'utf8');run.baseHash=hash(run.before)
  run.files=await Promise.all(scenario.editableFiles.map(async name=>({name,before:await readFile(join(workspace,name),'utf8')})))
  run.baseline=scenario.custom?{phase:'before',mode:'agent-tests',notRun:true,requiresManualReview:true,passed:0,failed:0,total:0,code:0,ok:false,command:'',output:'空白工作区没有预置业务验收测试。专家将根据需求编写测试，平台复跑；业务要求由用户最终验收。',at:stamp()}:await verify(run,scenario,run.before,'before');save(run)
  emit(run.id,'baseline',scenario.custom?'空白工作区已准备，等待专家实现需求、编写测试和使用说明':'修复前测试：'+run.baseline.passed+' 通过 / '+run.baseline.failed+' 失败')
}
function childEnv(run){return {PATH:'/usr/local/bin:/usr/bin:/bin',HOME:join(state,'work',run.id,'home'),TMPDIR:join(state,'work',run.id,'home','tmp'),LANG:'C.UTF-8',TZ:'Asia/Shanghai',NODE_ENV:'production',GIT_TERMINAL_PROMPT:'0',GIT_CONFIG_NOSYSTEM:'1'}}
const privilege=run=>['--reuid='+run.uid,'--regid='+run.uid,'--clear-groups','--no-new-privs','--bounding-set=-all','--inh-caps=-all','--ambient-caps=-all']
async function userCommand(run,command,args,cwd=run.workspace){try{const result=await exec('setpriv',[...privilege(run),command,...args],{cwd,env:childEnv(run),timeout:20000,maxBuffer:120000});return {code:0,text:result.stdout+result.stderr}}catch(e){return {code:typeof e.code==='number'?e.code:1,text:(e.stdout||'')+(e.stderr||e.message)}}}
async function verify(run,scenario,source,phase){
  // Use a fresh sibling directory under a root-owned parent: worker-controlled symlinks cannot redirect writes.
  const verifyRoot=join(state,'verify');await mkdir(verifyRoot,{recursive:true,mode:0o711});await chmod(verifyRoot,0o711)
  const directory=join(verifyRoot,randomUUID());await mkdir(directory,{mode:0o700});await writeFile(join(directory,scenario.file),source)
  await writeFile(join(directory,scenario.testFile),scenario.custom?run.files.find(f=>f.name===scenario.testFile).after:await readFile('/app/scenarios/'+scenario.id+'/'+scenario.testFile))
  if(scenario.custom)await writeFile(join(directory,'USAGE.md'),run.files.find(f=>f.name==='USAGE.md').after)
  for(const name of ['README.md','package.json'])await writeFile(join(directory,name),await readFile('/app/scenarios/'+scenario.id+'/'+name))
  await secureTree(directory,run.uid)
  const syntax=await userCommand(run,'node',['--check',scenario.file],directory)
  const result=await userCommand(run,'node',['--test','--test-reporter=tap',scenario.testFile],directory)
  await exec('pkill',['-KILL','-u',String(run.uid)]).catch(()=>{})
  return {phase,...testOutcome(result,{custom:scenario.custom,expectedTests:scenario.expectedTests,syntaxOk:syntax.code===0}),command:'node --check '+scenario.file+'\nnode --test --test-reporter=tap '+scenario.testFile,output:scrub((syntax.code===0?'语法检查通过\n':syntax.text+'\n')+result.text,30000),at:stamp()}
}
async function safeText(run,name){const path=join(run.workspace,name),actual=await realpath(path);if(actual!==path)throw Error('源码路径无效');const file=await open(path,constants.O_RDONLY|constants.O_NOFOLLOW);try{const stat=await file.stat();if(!stat.isFile()||stat.size>50000)throw Error('源码文件无效或过大');return await file.readFile('utf8')}finally{await file.close()}}
async function snapshotChanges(run,scenario){
  const files=[]
  for(const name of scenario.editableFiles){
    const before=await readFile('/app/scenarios/'+scenario.id+'/'+name,'utf8'),after=await safeText(run,name)
    const diff=await userCommand(run,'diff',['-u','--label','a/'+name,'--label','b/'+name,'/app/scenarios/'+scenario.id+'/'+name,join(run.workspace,name)])
    if(diff.code>1)throw Error('无法生成代码差异：'+name)
    files.push({name,before,after,changed:before!==after,diff:scrub(diff.text,110000)})
  }
  run.files=files;run.after=files.find(f=>f.name===scenario.file).after;run.changed=run.after!==run.before
  run.diff=files.map(f=>f.diff).join('')
}
async function checkWorkspace(run,scenario){
  const immutable=['README.md','package.json',...(scenario.custom?[]:[scenario.testFile])]
  const allowed=new Set([...scenario.editableFiles,...immutable,'.git'])
  if((await readdir(run.workspace)).some(name=>!allowed.has(name)))return '工作区包含未获授权的文件，请仅交付任务指定文件'
  for(const name of immutable)if(await safeText(run,name)!==await readFile('/app/scenarios/'+scenario.id+'/'+name,'utf8'))return '检测到 '+name+' 被修改，请保持工作区约定不变'
  if(scenario.custom&&run.files.some(f=>!f.changed||!f.after.trim()))return '自定义任务需交付源码、实际测试和使用说明，请完成全部三个文件'
  return ''
}
async function runHarness(run,prompt){
  await mkdir(join(state,'work',run.id,'home','tmp'),{recursive:true,mode:0o700});await chown(join(state,'work',run.id,'home','tmp'),run.uid,run.uid)
  const runToken=randomBytes(32).toString('base64url');proxyTokens.set(runToken,{runId:run.id,calls:0})
  const env={...childEnv(run),WORK_DSH_MODEL:model,WORK_DSH_MODEL_URL:'http://127.0.0.1:'+port+'/model/v1',WORK_DSH_MODEL_TOKEN:runToken}
  const child=spawn('setpriv',[...privilege(run),'node','/app/execute.mjs'],{cwd:run.workspace,env,stdio:['pipe','pipe','pipe'],detached:true})
  const context={child,stopped:false};running.set(run.id,context)
  child.stdin.end(JSON.stringify({workspace:run.workspace,prompt,sessionId:run.sessionId}))
  let buffer='',lastResult=null,lastError='',stderr='',count=0
  const timeout=setTimeout(()=>{context.timedOut=true;killTree(context)},300000)
  child.stdout.on('data',data=>{
    buffer+=data; if(buffer.length>600000){context.invalidOutput=true;killTree(context);return}
    let end
    while((end=buffer.indexOf('\n'))>=0){const line=buffer.slice(0,end);buffer=buffer.slice(end+1);try{
      const event=JSON.parse(line);count++;if(count>1000){context.invalidOutput=true;killTree(context);return}
      const active=store.run(run.id);if(!active)continue
      if(event.kind==='status'&&typeof event.data.sessionId==='string'&&!active.sessionId){active.sessionId=event.data.sessionId;save(active)}
      if(event.kind==='tool_call'){active.toolCalls++;save(active);emit(run.id,'tool','调用 '+event.data.name,event.data)}
      if(event.kind==='tool_result')emit(run.id,event.data.isError?'tool_error':'tool_result',event.data.isError?'工具返回错误':'工具已返回',event.data)
      if(event.kind==='message'&&event.data.text)emit(run.id,'message',event.data.text)
      if(event.kind==='result')lastResult=event.data
      if(event.kind==='error'){lastError=scrub(event.data.message,3000);emit(run.id,'error',lastError)}
    }catch{emit(run.id,'runtime','Harness 输出格式异常')}}
  })
  child.stderr.on('data',data=>{stderr=(stderr+data.toString()).slice(-5000)})
  const code=await new Promise(resolve=>{child.once('error',()=>resolve(1));child.once('close',resolve)})
  clearTimeout(timeout);proxyTokens.delete(runToken);running.delete(run.id)
  // Each run owns a unique UID: reap escaped/background children before independent verification.
  await exec('pkill',['-KILL','-u',String(run.uid)]).catch(()=>{})
  if(context.stopped||store.run(run.id)?.status==='stopping')return {stopped:true}
  if(context.timedOut)throw Error('本轮执行超过5分钟，已停止；可重试或补充更明确的要求')
  if(code!==0||!lastResult||lastResult.reason?.kind!=='completed')throw Error('Harness 本轮未正常完成。'+scrub(lastError||stderr||lastResult?.answer||'请查看执行记录',1700))
  return lastResult
}
function killTree(context){try{process.kill(-context.child.pid,'SIGTERM')}catch{};const hard=setTimeout(()=>{try{process.kill(-context.child.pid,'SIGKILL')}catch{}},8000);hard.unref()}
async function execute(run){
  const scenario=workspaces.find(s=>s.id===run.scenarioId),{engine,repo}=engineFor(run)
  run.status='running';save(run);emit(run.id,'start','启动 DeepSeek Harness，开始真实执行')
  try{
    if(!run.workspace)await prepare(run,scenario)
    if(['stopped','stopping'].includes(store.run(run.id)?.status)){run=store.run(run.id);run.status='stopped';save(run);return}
    const assignment=latestAssignment(repo.tickets.get(run.ticketId));if(assignment.state==='pending')engine.assignmentStarted(run.ticketId,assignment.id)
    const ticket=repo.tickets.get(run.ticketId);if(ticket.undelivered.length){engine.inputsDelivered(run.ticketId,assignment.id,ticket.undelivered);engine.inputsRead(run.ticketId,ticket.undelivered)}
    const result=await runHarness(run,run.nextPrompt||run.prompt)
    run=store.run(run.id)
    if(result.stopped){if(run.workspace)await snapshotChanges(run,scenario).catch(()=>{});run.status='stopped';save(run);emit(run.id,'stopped','任务已停止，已生成的代码修改保留供查看');return}
    run.sessionId=result.sessionId;run.answer=scrub(result.answer,18000);run.status='verifying';save(run)
    await snapshotChanges(run,scenario)
    const scopeError=await checkWorkspace(run,scenario)
    run.verification=await verify(run,scenario,run.after,'after')
    if(!scenario.custom)run.verification.testsUnchanged=(await safeText(run,scenario.testFile))===(await readFile('/app/scenarios/'+scenario.id+'/'+scenario.testFile,'utf8'))
    run.verification.scopeOk=!scopeError
    if(scopeError)run.verification.ok=false
    if(['stopped','stopping'].includes(store.run(run.id)?.status)){run.status='stopped';save(run);return}
    if(scopeError||!run.changed||!run.verification.ok){run.status='failed';run.error=scopeError||(!run.changed?'未产生源码修改':scenario.custom?'平台检查未通过：语法须正确，实际测试须全部通过，不能保留跳过或待办测试':'平台独立验收未通过');engine.report(run.ticketId,{state:'failed',summary:run.error})}
    else {run.status='review';delete run.error;engine.report(run.ticketId,{state:'ready',summary:run.answer||'代码和测试已交付，等待人工验收'})}
    run.finishedAt=stamp();delete run.nextPrompt;save(run)
    emit(run.id,'verification',(scenario.custom?'平台复跑专家编写的测试：':'修复后测试：')+run.verification.passed+' 通过 / '+run.verification.failed+' 失败',{command:run.verification.command,code:run.verification.code,mode:run.verification.mode,requiresManualReview:!!scenario.custom,scopeOk:!scopeError,...(!scenario.custom?{testsUnchanged:run.verification.testsUnchanged}:{})})
  }catch(error){run=store.run(run.id);if(run.workspace)await snapshotChanges(run,scenario).catch(()=>{});if(run.status==='stopping'){run.status='stopped'}else{run.status='failed';run.error=scrub(error.message,2400);try{engine.report(run.ticketId,{state:'failed',summary:run.error})}catch{}}run.finishedAt=stamp();save(run);emit(run.id,'failed',run.error||'任务已停止')}
}
async function pump(){if(scheduling||stopping)return;scheduling=true;try{while(!stopping){const run=store.runs().reverse().find(r=>r.status==='queued');if(!run)break;activeId=run.id;await execute(run);activeId=null}}finally{activeId=null;scheduling=false}}
async function action(run,body){const {engine}=engineFor(run)
  if(body.action==='stop'){
    if(!['queued','running','verifying'].includes(run.status))fail('当前状态不能停止',409)
    engine.stopTicket(run.ticketId,'用户从工作台停止');run.status=activeId===run.id?'stopping':'stopped';save(run)
    const context=running.get(run.id);if(context){context.stopped=true;killTree(context)}emit(run.id,'stopping','已请求停止当前执行');return view(run,true)
  }
  if(body.action==='accept'){
    if(run.status!=='review'||!run.verification?.ok)fail('只能验收测试已通过的任务',409)
    engine.threadClosed({source:'work',id:run.id+':review'},'closed',stamp());run.status='accepted';run.acceptedAt=stamp();save(run);emit(run.id,'accepted','人工验收已通过；修改仍为本地交付，未提交 GitHub');return view(run,true)
  }
  if(body.action==='retry'){
    if(!['failed','review'].includes(run.status))fail('当前状态不能重试',409)
    const note=String(body.note||'').trim();if(note.length>2000)fail('补充说明最多2000字')
    if(run.round>=4)fail('每个任务最多执行4轮，请重新派发独立任务',409)
    engine.report(run.ticketId,{state:'failed',summary:note||'用户请求重新检查'})
    engine.retryTicket(run.ticketId);run.status='queued';run.round++;run.nextPrompt=run.prompt+'\n\n继续上一任务。'+(note?'用户补充：'+note+'\n':'')+(run.scenarioId==='custom'?'在授权的三个文件内完善实现、测试和使用说明，不得跳过测试。':'仅修复授权源码，保持原始测试不变。')+'运行 npm test 后报告。'+(run.error?'上次平台验收：'+run.error:'')
    delete run.error;delete run.verification;delete run.finishedAt;save(run);emit(run.id,'queued','已保留原始要求、工作目录和会话，等待继续执行',note?{text:note}:undefined);void pump();return view(run,true)
  }
  fail('未知操作')
}
for(const run of store.runs())if(['running','verifying','stopping'].includes(run.status)){
  run.status=run.status==='stopping'?'stopped':'failed';run.error='运行服务曾重启，本次执行未完成，请人工重试';
  try{const {engine}=engineFor(run);if(run.status==='stopped')engine.stopTicket(run.ticketId,'重启前用户已请求停止');else engine.report(run.ticketId,{state:'failed',summary:run.error})}catch{}
  save(run)
}

const server=http.createServer(async(req,res)=>{try{
  const url=new URL(req.url,'http://localhost')
  if(url.pathname==='/health'){reply(res,200,{status:'ok',engine:'DeepSeek Harness',version:'0.2.1-rc.3'});return}
  if(url.pathname==='/model/v1/chat/completions'){
    const bearer=(req.headers.authorization||'').replace(/^Bearer /,'');const grant=proxyTokens.get(bearer)
    if(!grant||req.method!=='POST')fail('Invalid runtime token',403)
    if(++grant.calls>24)fail('本轮模型调用已达演示限制',429)
    const body=await jsonBody(req,1500000);body.model=model
    const upstream=await fetch(modelURL.replace(/\/+$/,'')+'/chat/completions',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+modelKey},body:JSON.stringify(body),signal:AbortSignal.timeout(240000)})
    res.writeHead(upstream.status,{'Content-Type':upstream.headers.get('content-type')||'application/json','Cache-Control':'no-store'})
    if(upstream.body)Readable.fromWeb(upstream.body).pipe(res);else res.end();return
  }
  if(!equal((req.headers.authorization||'').replace(/^Bearer /,''),token))fail('Unauthorized',401)
  const who=identity(req)
  if(url.pathname==='/status'&&req.method==='GET'){reply(res,200,{ready:!!modelURL&&!!modelKey,engine:'DeepSeek Harness',version:'0.2.1-rc.3',model,active:running.size,scenarios,workspaces,github:{configured:false,note:'当前交付独立工作区的代码补丁；发布PR需配置目标仓库与专用GitHub账号'}});return}
  if(url.pathname==='/tasks'&&req.method==='GET'){reply(res,200,store.runs().filter(r=>r.tenantId===who.tenantId&&r.userId===who.userId).slice(0,80).map(r=>view(r)));return}
  if(url.pathname==='/tasks'&&req.method==='POST'){if(!modelURL||!modelKey)fail('模型服务尚未配置',409);reply(res,200,await create(who,await jsonBody(req)));return}
  const match=url.pathname.match(/^\/tasks\/([a-f0-9-]{36})(?:\/(action|patch))?$/)
  if(match){const run=owned(match[1],who)
    if(match[2]==='action'&&req.method==='POST'){reply(res,200,await action(run,await jsonBody(req)));return}
    if(match[2]==='patch'&&req.method==='GET'){if(!run.diff)fail('暂无代码补丁',404);res.writeHead(200,{'Content-Type':'text/plain; charset=utf-8','Content-Disposition':'attachment; filename="'+run.id+'.patch"'});res.end(run.diff);return}
    if(!match[2]&&req.method==='GET'){reply(res,200,view(run,true));return}}
  fail('Not found',404)
}catch(error){if(!res.headersSent)reply(res,error.status||500,{error:scrub(error.message,2000)});else res.destroy()}})
server.listen(port,'0.0.0.0',()=>{console.log('Work Harness runner ready');void pump()})
process.on('SIGTERM',()=>{stopping=true;for(const context of running.values())killTree(context);server.close();setTimeout(()=>process.exit(0),9000).unref()})
