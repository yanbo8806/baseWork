import test from 'node:test';
import assert from 'node:assert/strict';
import {createSafetyDemo,createEmptySafetyData,validateSafetyData} from '../extensions/screen-kit/safety-data.mjs';
for(const product of ['fire-v1','geology-v1']){
 test(product+' has a dedicated validated schema and independent demo data',()=>{const a=createSafetyDemo(product),b=createSafetyDemo(product);assert.doesNotThrow(()=>validateSafetyData(a,product));a.points[0].name='changed';assert.notEqual(a.points[0].name,b.points[0].name);assert.throws(()=>validateSafetyData(a,product==='fire-v1'?'geology-v1':'fire-v1'));});
 test(product+' empty customer data preserves nulls without copying sample records',()=>{const empty=createEmptySafetyData(product);assert.doesNotThrow(()=>validateSafetyData(empty,product));assert.ok(Object.values(empty.metrics).every(v=>v===null));assert.equal(empty.events.length,0);assert.equal(empty.points.length,0);});
 test(product+' rejects ownership injection, dangling point references and inconsistent events',()=>{let data=createSafetyDemo(product);assert.throws(()=>validateSafetyData({...data,tenantId:1},product));data.events[0].pointId='not-found';assert.throws(()=>validateSafetyData(data,product));data=createSafetyDemo(product);data.events[0].state='closed';assert.throws(()=>validateSafetyData(data,product));data=createSafetyDemo(product);data.devices[0].online=data.devices[0].total+1;assert.throws(()=>validateSafetyData(data,product));});
}
