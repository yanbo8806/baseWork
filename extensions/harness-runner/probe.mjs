import {DeepSeekHarness} from '@deepseek-ai/dsh-sdk-client'
import {mkdir,writeFile} from 'node:fs/promises'
const root='/state/probe'
await mkdir(root+'/workspace',{recursive:true})
await writeFile(root+'/workspace/hello.txt','hello from Work\n')
const h=new DeepSeekHarness({profile:'sdk-minimal',dshHome:root+'/home',cwd:root+'/workspace',processCwd:root+'/workspace',patches:['/app/runtime.cordis.yml'],provider:'work-model',model:process.env.WORK_DSH_MODEL,initializeTimeoutMs:60000,requestTimeoutMs:180000,env:{...process.env,DSH_SYSTEM_PROMPT:'只读取当前目录 hello.txt，回复文件内容。'}})
try{
  const result=await h.run('请用工具读取 hello.txt，然后只回复文件内容。',{onNotification:n=>{if(n.method==='agent.status')console.log('status',JSON.stringify(n.params))}})
  await writeFile(root+'/result.json',JSON.stringify(result,null,2))
  console.log('ANSWER',result.finalResponse)
  console.log('EVENTS',result.events?.map(e=>e.type))
}finally{await h.close()}
