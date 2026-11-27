import test from 'node:test'
import assert from 'node:assert/strict'
import {mkdtempSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {Store} from '../store.mjs'
import {Engine,latestAssignment} from '../dist/core/index.mjs'

function create(){const path=join(mkdtempSync(join(tmpdir(),'harness-store-')),'control','state.sqlite');return {path,store:new Store(path)}}
test('domain writes roll back atomically',()=>{
 const {store}=create(),repo=store.repository('tenant-a')
 assert.throws(()=>repo.atomic(()=>{repo.triggers.save({id:'event-a',text:'not committed'});throw Error('rollback')}))
 assert.equal(repo.triggers.get('event-a'),undefined)
 store.db.close()
})
test('scoped records persist and never leak to another task scope',()=>{
 const {path,store}=create();store.repository('tenant-a:task-1').triggers.save({id:'same',text:'private A'});store.db.close()
 const reopened=new Store(path)
 assert.equal(reopened.repository('tenant-a:task-1').triggers.get('same').text,'private A')
 assert.equal(reopened.repository('tenant-b:task-1').triggers.get('same'),undefined)
 reopened.db.close()
})
test('request identity is unique per tenant and user',()=>{
 const {store}=create()
 store.save({id:'a',tenantId:1,userId:1,requestKey:'once',status:'queued'})
 assert.throws(()=>store.save({id:'b',tenantId:1,userId:1,requestKey:'once'}))
 store.save({id:'c',tenantId:2,userId:1,requestKey:'once'})
 assert.equal(store.runs().length,2)
 store.db.close()
})
test('real upstream Engine uses the persistent adapter and completes local review',()=>{
 const {store}=create(),repo=store.repository('1:1:task')
 const engine=new Engine({repo,scope:{scope:()=>({listened:true,observed:false})},
  policy:()=>({version:'v1',paused:false,evalTimeoutMs:1000,gate:()=>({admissible:true,strength:'explicit',basis:{via:'addressed',addressed:'direct'}}),revalidate:()=>true,admitsInferred:()=>false}),
  assessor:{request:()=>{}},executor:{start:()=>{},deliver:()=>{},stop:()=>{}},outbox:{send:()=>{},status:()=>undefined,withdraw:()=>{}}})
 const trigger={id:'request',source:'work',threads:[{source:'work',id:'task'}],actor:{source:'work',id:'1'},human:true,addressed:'direct',at:new Date().toISOString(),text:'fix demo',meta:{}}
 assert.equal(engine.receive(trigger),'stored');assert.equal(engine.receive(trigger),'duplicate')
 const decision=engine.decide('request',{kind:'accept',title:'demo',scope:'demo only',reason:'explicit'})
 const id=decision.ticketId
 engine.bindThread(id,{source:'work',id:'review'},true)
 engine.assignmentStarted(id,latestAssignment(repo.tickets.get(id)).id)
 engine.report(id,{state:'ready',summary:'tests pass'})
 assert.equal(repo.tickets.get(id).ended,undefined)
 engine.threadClosed({source:'work',id:'review'},'closed',new Date().toISOString())
 assert.equal(repo.tickets.get(id).ended.outcome,'closed')
 store.db.close()
})
