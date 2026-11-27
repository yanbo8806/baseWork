import {workspaces} from './scenarios.mjs'

const reject=message=>{const error=Error(message);error.status=400;throw error}
function field(value,label,max){
  if(value==null)return ''
  if(typeof value!=='string')reject(label+'必须是文本')
  const text=value.replace(/\r\n/g,'\n').trim()
  if(text.length>max||text.includes('\0'))reject(label+'最多'+max+'字，不能包含空字符')
  return text
}
/** Keep submitted requirements separate from immutable workspace boundaries and test gates. */
export function normalizeTaskRequest(body){
  if(!body||typeof body!=='object'||Array.isArray(body))reject('请填写任务内容')
  const workspace=workspaces.find(s=>s.id===body.scenarioId)
  if(!workspace)reject('请选择已提供的工作区')
  const title=field(body.title,'任务名称',80)
  const description=field(body.description,'需求说明',6000)
  const acceptanceCriteria=field(body.acceptanceCriteria,'验收要求',2000)
  const note=field(body.note,'补充说明',2000)
  const custom=workspace.custom===true
  if((custom||title||description||acceptanceCriteria)&&(!title||!description||!acceptanceCriteria))reject('派发任务需要任务名称、需求说明和验收要求')
  const requestKey=field(body.requestKey,'提交标识',100)
  if(!/^[A-Za-z0-9_-]{16,100}$/.test(requestKey))reject('提交标识无效')
  const submitted=description||workspace.prompt
  const criteria=acceptanceCriteria||(custom?'按用户需求交付':'保持示例仓库原始测试不变，修复后全部通过；新增要求交由人工验收。')
  const prompt=[
    '任务名称：'+(title||workspace.title),
    '需求说明：\n'+submitted,
    note?'补充说明：\n'+note:'',
    '验收要求：\n'+criteria,
    '执行范围：仅当前独立工作区。允许修改 '+workspace.editableFiles.join('、')+'。',
    custom?'编写真实实现和 app.test.mjs（node:test），使用 Node.js 标准库，不安装外部依赖。编写 USAGE.md 使用说明。运行 npm test。平台会检查语法并复跑你编写的测试，业务需求最终由用户验收。':'先读取 README 和原始测试，示例的既有契约和验收测试必须保留；仅修改授权源码文件。若用户新增要求与既有契约冲突，说明冲突，不私自修改测试。运行 npm test。',
    '不得修改 README.md、package.json、Git 元数据；不访问其他目录、凭据、网络或远端仓库。真实使用工具完成后，用中文报告修改和检查结果。'
  ].filter(Boolean).join('\n\n')
  return {scenarioId:workspace.id,requestKey,title:title||workspace.title,description:submitted,acceptanceCriteria:criteria,note,
    taskType:description?'dispatch':'demo',workspaceName:workspace.workspaceName,editableFiles:workspace.editableFiles,
    assignee:'研发协作专家',verificationMode:custom?'agent-tests':'original-tests',prompt}
}

export function sameTaskRequest(run,request){
  if(run.scenarioId!==request.scenarioId)return false
  if(run.description===undefined){
    const workspace=workspaces.find(s=>s.id===request.scenarioId)
    return request.taskType==='demo'&&run.title===request.title&&run.prompt===workspace.prompt+(request.note?'\n用户补充要求：'+request.note:'')
  }
  return ['title','description','acceptanceCriteria','note'].every(key=>(run[key]||'')===(request[key]||''))
}
