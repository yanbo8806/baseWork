import {DeepSeekHarness} from '@deepseek-ai/dsh-sdk-client'

let inputText=''
for await(const chunk of process.stdin)inputText+=chunk
const input=JSON.parse(inputText)
const output=(kind,data)=>process.stdout.write(JSON.stringify({kind,data})+'\n')
const textOf=blocks=>(blocks||[]).filter(b=>b.type==='text').map(b=>b.text).join('\n')
const h=new DeepSeekHarness({profile:'sdk-minimal',dshHome:process.env.HOME,cwd:input.workspace,processCwd:input.workspace,
  patches:['/app/runtime.cordis.yml'],provider:'work-model',model:process.env.WORK_DSH_MODEL,maxTokens:4096,
  initializeTimeoutMs:60000,requestTimeoutMs:270000,env:process.env})
let closing=false
const close=async()=>{if(closing)return;closing=true;await h.close()}
process.on('SIGTERM',()=>{close().finally(()=>process.exit(143))})
try {
  const onNotification=n=>{
    if(n.method==='session.status'){output('status',n.params);return}
    if(n.method!=='session.event')return
    const e=n.params.event,d=e.data||{}
    if(e.type==='tool/call')output('tool_call',{seq:e.seq,time:e.time,callId:d.callId,name:d.name,arguments:d.arguments})
    if(e.type==='tool/result')output('tool_result',{seq:e.seq,time:e.time,callId:d.message?.toolCallId,isError:!!d.message?.isError,text:textOf(d.message?.content)})
    if(e.type==='assistant/message')output('message',{seq:e.seq,time:e.time,text:textOf(d.message?.content),usage:d.usage})
    if(e.type==='turn/end')output('turn_end',{seq:e.seq,time:e.time,reason:d.reason})
  }
  let result
  if(input.sessionId){const session=await h.resumeSession(input.sessionId);result=await session.run(input.prompt,{onNotification})}
  else result=await h.run(input.prompt,{onNotification})
  const final=result.events?.filter(e=>e.type==='turn/end').at(-1)?.data?.reason
  output('result',{sessionId:result.sessionId,answer:result.finalResponse,reason:final})
  if(final?.kind!=='completed')process.exitCode=2
} catch(error) {
  output('error',{message:error.message||String(error)})
  process.exitCode=1
} finally {await close()}
