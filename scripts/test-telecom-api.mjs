import fs from 'node:fs';
import assert from 'node:assert/strict';
import { createTelecomDemo } from '../extensions/screen-kit/telecom-data.mjs';

const origin = 'http://127.0.0.1:8080/admin-api';
const accounts = JSON.parse(fs.readFileSync('.runtime/demo-accounts.json','utf8'));
const checks = [];
const record = (label, condition) => { assert.ok(condition, label); checks.push(label); console.log('PASS', label); };
async function login(account, tenant) {
  const response = await fetch(origin + '/system/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json', 'tenant-id': String(tenant) }, body: JSON.stringify({ username: account.username, password: account.password }), signal: AbortSignal.timeout(20000) });
  const result = await response.json(); assert.equal(result.code,0,'Test login failed');
  const call = async (path, data, method = data ? 'POST' : 'GET') => {
    const result = await (await fetch(origin + path, { method, headers: { 'Content-Type':'application/json', 'tenant-id':String(tenant), Authorization: 'Bearer ' + resultToken }, body: data ? JSON.stringify(data) : undefined, signal: AbortSignal.timeout(20000) })).json();
    return result;
  };
  const resultToken = result.data.accessToken;
  return call;
}
const admin = await login(accounts.admin, 1);
const list = await admin('/work/screen-instances'); assert.equal(list.code,0);
const name = '咸阳客响运营大屏（独立演示）';
let saved = list.data.find(row => row.name === name && row.dataKind === 'demo');
if (!saved) { const result = await admin('/work/screen-instances', { name, dataKind:'demo', payload:createTelecomDemo() }); assert.equal(result.code,0); saved = result.data; }
const delivered = (await admin('/work/screen-instances/' + saved.id)).data;
record('Delivered screen reads its own typed dataset', delivered.payload.metrics.oltDevices === 1362 && delivered.payload.schema === 'work.telecom-screen.v1');
fs.writeFileSync('.runtime/telecom-screen/instance.json',JSON.stringify({ id: saved.id, name, url:'http://localhost:8080/t/1/report/telecom-screen?instance='+saved.id },null,2));

let temporary;
if (fs.existsSync('.runtime/telecom-screen/test-instance.json')) {
  const previous=JSON.parse(fs.readFileSync('.runtime/telecom-screen/test-instance.json','utf8'));
  temporary=await admin('/work/screen-instances/'+previous.id);
}
if (!temporary || temporary.code!==0 || temporary.data.lifecycle==='archived') temporary = await admin('/work/screen-instances', { name:'QA 独立大屏隔离 ' + Date.now(), dataKind:'demo', payload:createTelecomDemo() });
assert.equal(temporary.code,0); const test = temporary.data, priorRevision=test.revision;
fs.writeFileSync('.runtime/telecom-screen/test-instance.json',JSON.stringify({id:test.id,name:test.name,tenantId:1},null,2));
const edited = structuredClone(test.payload); edited.metrics.oltDevices=77; edited.qualityTrend[0].value=900;
const updated=await admin('/work/screen-instances/'+test.id,{name:test.name,dataKind:'demo',revision:priorRevision,payload:edited},'PUT');
record('Independent data save increments revision and survives reload',updated.code===0&&updated.data.revision===priorRevision+1&&(await admin('/work/screen-instances/'+test.id)).data.payload.metrics.oltDevices===77);
record('Updating one instance leaves another unchanged',(await admin('/work/screen-instances/'+saved.id)).data.payload.metrics.oltDevices===1362);
const stale=await admin('/work/screen-instances/'+test.id,{name:test.name,dataKind:'demo',revision:priorRevision,payload:test.payload},'PUT');
record('Stale revision is rejected, without overwriting data',stale.code===409&&(await admin('/work/screen-instances/'+test.id)).data.payload.metrics.oltDevices===77);
const bad=await admin('/work/screen-instances',{name:'must-not-create',dataKind:'demo',payload:createTelecomDemo(),tenantId:163});
record('Client cannot override tenant ownership',bad.code===400);
const badPayload=createTelecomDemo(); badPayload.metrics.onlineRate=101;
record('Server validates business ranges',(await admin('/work/screen-instances/'+test.id,{name:test.name,dataKind:'demo',revision:updated.data.revision,payload:badPayload},'PUT')).code===400);
const demo = await login(accounts.demo,1);
const denied=await demo('/work/screen-instances/'+saved.id);
record('Different user in same tenant cannot read the instance',denied.code===404||denied.code===403);
const deniedWrite=await demo('/work/screen-instances/'+saved.id,{name, dataKind:'demo',revision:delivered.revision,payload:createTelecomDemo()},'PUT');
record('Different user in same tenant cannot overwrite the instance',deniedWrite.code===404||deniedWrite.code===403);
const tenants=JSON.parse(fs.readFileSync('.runtime/module-tenants.json','utf8')).tenants;
const tenant=tenants.find(item=>item.id===166)||tenants[tenants.length-1];
const other=await login(tenant,tenant.id);
const outside=await other('/work/screen-instances/'+saved.id);
record('Different tenant cannot read the instance',outside.code===404||outside.code===403);
const anonymous=await (await fetch(origin+'/work/screen-instances/'+saved.id,{headers:{'tenant-id':'1'},signal:AbortSignal.timeout(15000)})).json();
record('Anonymous access is denied',anonymous.code===401||anonymous.code===403);
fs.writeFileSync('.runtime/telecom-screen/api-verification.json',JSON.stringify({checks,instanceId:saved.id,testInstanceId:test.id,isolation:'tenant+owner+instance; separate table, shared database',testedAt:new Date().toISOString()},null,2));
console.log('Verified',checks.length,'checks; no platform business records were read or changed.');
