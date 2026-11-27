import test from 'node:test'
import assert from 'node:assert/strict'
import {normalizeTaskRequest,sameTaskRequest} from '../task-request.mjs'
import {customWorkspace,scenarios} from '../scenarios.mjs'

const request=()=>({scenarioId:'custom',requestKey:'dispatch-request-0001',...customWorkspace.example})

test('submitted requirements and acceptance stay separate from runtime instructions',()=>{
  const input=request(),result=normalizeTaskRequest(input)
  for(const field of ['title','description','acceptanceCriteria'])assert.equal(result[field],input[field])
  assert.equal(result.taskType,'dispatch')
  assert.equal(result.verificationMode,'agent-tests')
  assert.ok(result.prompt.includes(input.description)&&result.prompt.includes(input.acceptanceCriteria))
  assert.deepEqual(result.editableFiles,['app.mjs','app.test.mjs','USAGE.md'])
  assert.ok(result.prompt.includes('不访问其他目录'))
})

test('quick demos remain backward compatible including original idempotency records',()=>{
  for(const scenario of scenarios){
    const input={scenarioId:scenario.id,requestKey:'old-demo-request-001',note:'检查边界'}
    const result=normalizeTaskRequest(input)
    assert.equal(result.taskType,'demo')
    assert.equal(result.description,scenario.prompt)
    const old={scenarioId:scenario.id,title:scenario.title,prompt:scenario.prompt+'\n用户补充要求：检查边界'}
    assert.ok(sameTaskRequest(old,result))
    assert.equal(sameTaskRequest(old,{...result,note:'不同要求'}),false)
  }
})

test('request key cannot silently overwrite title, requirements, acceptance, note or workspace',()=>{
  const first=normalizeTaskRequest(request())
  assert.ok(sameTaskRequest(first,normalizeTaskRequest(request())))
  for(const field of ['title','description','acceptanceCriteria','note','scenarioId'])assert.equal(sameTaskRequest(first,{...first,[field]:'changed'}),false,field)
})

test('reject incomplete dispatch, invalid shapes, types, oversized text and arbitrary workspaces',()=>{
  for(const input of [null,[],42,{...request(),scenarioId:'../secret'},...['title','description','acceptanceCriteria'].map(field=>({...request(),[field]:'  '})),
    {...request(),title:12},{...request(),description:{}},{...request(),note:[]},{...request(),title:'a'.repeat(81)},
    {...request(),description:'中'.repeat(6001)},{...request(),acceptanceCriteria:'a'.repeat(2001)},
    {...request(),description:'test\0text'},{...request(),requestKey:'short'},
    {scenarioId:'meeting',requestKey:'incomplete-form-001',title:'用户的任务'}]){
    assert.throws(()=>normalizeTaskRequest(input),e=>e.status===400)
  }
})

test('normalize whitespace but preserve multiline Chinese content within accepted limits',()=>{
  const result=normalizeTaskRequest({...request(),description:'  中文第一行\r\n第二行  ',acceptanceCriteria:'中'.repeat(2000)})
  assert.equal(result.description,'中文第一行\n第二行')
  assert.equal(result.acceptanceCriteria.length,2000)
})
