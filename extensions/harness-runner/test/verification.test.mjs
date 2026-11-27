import test from 'node:test'
import assert from 'node:assert/strict'
import {execFileSync,spawnSync} from 'node:child_process'
import {mkdtempSync,writeFileSync,rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join,resolve,sep} from 'node:path'
import {fileURLToPath} from 'node:url'
import {testOutcome} from '../verification.mjs'
const childEnv={...process.env}
delete childEnv.NODE_TEST_CONTEXT

test('blank custom workspace does not pass on a TODO placeholder',()=>{
  const file=fileURLToPath(new URL('../scenarios/custom/app.test.mjs',import.meta.url))
  const text=execFileSync(process.execPath,['--test','--test-reporter=tap',file],{encoding:'utf8',env:childEnv})
  const result=testOutcome({code:0,text},{custom:true})
  assert.equal(result.ok,false)
  assert.equal(result.todo,1)
})

test('actual Node outcomes require executed tests, no skipped tests, and valid syntax',()=>{
  const dir=mkdtempSync(join(tmpdir(),'harness-check-'))
  try{
    const file=join(dir,'check.test.mjs')
    for(const [source,expected] of [
      ["import test from 'node:test'; import assert from 'node:assert/strict'; test('pass',()=>assert.equal(2+2,4));",true],
      ["import test from 'node:test'; test.skip('skipped',()=>{});",false],
      ["import test from 'node:test'; test('fails',()=>{throw Error('actual failure')});",false],
      ["import test from 'node:test'; test('pass',()=>{}); test.todo('unfinished');",false]
    ]){
      writeFileSync(file,source)
      const child=spawnSync(process.execPath,['--test','--test-reporter=tap',file],{encoding:'utf8',env:childEnv}),input={code:child.status,text:child.stdout+child.stderr}
      const result=testOutcome(input,{custom:true})
      assert.equal(result.ok,expected)
      assert.equal(result.mode,'agent-tests')
      assert.equal(result.requiresManualReview,true)
      assert.equal(result.testsUnchanged,undefined)
      assert.equal(testOutcome(input,{custom:true,syntaxOk:false}).ok,false)
      if(expected){
        assert.equal(testOutcome(input,{expectedTests:1}).ok,true)
        assert.equal(testOutcome(input,{expectedTests:6}).ok,false)
      }
    }
    assert.equal(testOutcome({code:0,text:''},{custom:true}).ok,false)
  }finally{assert.ok(resolve(dir).startsWith(resolve(tmpdir())+sep+'harness-check-'));rmSync(dir,{recursive:true,force:true})}
})
