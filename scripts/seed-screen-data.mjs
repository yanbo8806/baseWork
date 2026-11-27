/** Explicit local/customer demo seeding; never overwrites an existing instance or grants permissions. */
import fs from 'node:fs';
import path from 'node:path';
import { createTelecomDemo } from '../extensions/screen-kit/telecom-data.mjs';
import { createSafetyDemo, productDefinition, productCollections } from '../extensions/screen-kit/safety-data.mjs';

const flags = new Map();
for (let index = 2; index < process.argv.length; index += 2) {
  const key = process.argv[index], value = process.argv[index + 1];
  if (!key?.startsWith('--') || !value || value.startsWith('--')) throw new Error('Options require values');
  flags.set(key.slice(2), value);
}
const origin = flags.get('origin') || 'http://localhost:8080';
const tenant = flags.get('tenant');
const output = flags.get('output');
const accountFile = flags.get('account-file');
const product = flags.get('product') || 'telecom-v1';
const safety = product !== 'telecom-v1' ? productDefinition(product) : null;
if (!tenant || !/^\d+$/.test(tenant) || !accountFile || !output) {
  throw new Error('Required: --tenant ID --account-file PATH --output PATH; optional --origin URL --account-key KEY --name NAME');
}
const url = new URL(origin);
if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.pathname !== '/') throw new Error('Use an origin without credentials or a path');
const stored = JSON.parse(fs.readFileSync(accountFile, 'utf8'));
const account = flags.has('account-key') ? stored[flags.get('account-key')] : stored;
if (!account?.username || !account?.password) throw new Error('Missing account credentials');
let token;
async function api(endpoint, data) {
  const headers = { 'Content-Type': 'application/json', 'tenant-id': tenant };
  if (token) headers.Authorization = 'Bearer ' + token;
  const result = await (await fetch(url.origin + '/admin-api' + endpoint, {
    method: data ? 'POST' : 'GET', headers, body: data ? JSON.stringify(data) : undefined,
    signal: AbortSignal.timeout(30000)
  })).json();
  if (result.code !== 0) throw new Error(endpoint + ' failed: ' + result.code + ' ' + result.msg);
  return result.data;
}
const auth = await api('/system/auth/login', { username: account.username, password: account.password });
token = auth.accessToken;
const deployment = await api('/work/deployment');
if (deployment.mode === 'standalone' && String(deployment.tenantId) !== tenant) throw new Error('Wrong fixed enterprise');
const name = flags.get('name') || (safety ? safety.name+'大屏（独立演示）' : '客响运营大屏（独立数据演示）');
let instance;
if (fs.existsSync(output)) {
  const prior = JSON.parse(fs.readFileSync(output, 'utf8'));
  if (prior.origin !== url.origin || String(prior.tenantId) !== tenant) throw new Error('Seed receipt belongs to another deployment');
  instance = await api('/work/screen-instances/' + prior.id);
} else {
  const matches = (await api('/work/screen-instances?product='+product)).filter(row => row.name === name);
  if (matches.length > 1) throw new Error('Multiple existing instances have this name; select one explicitly');
  if (matches.length === 1) instance = await api('/work/screen-instances/' + matches[0].id);
}
if (instance && (instance.ownerUserId !== auth.userId || instance.product !== product || instance.dataKind !== 'demo' || instance.lifecycle === 'archived')) {
  throw new Error('Existing instance is not an owned active demo; nothing modified');
}
const created = !instance;
if (created) {
  const payload = safety ? createSafetyDemo(product) : createTelecomDemo();
  const now = new Date();
  if (!safety) payload.meta.updatedAt = now.toISOString();
  payload.meta.dataLabel = '独立演示数据 · 手工示例 · 非生产统计';
  payload.qualityTrend?.forEach((row, index, points) => {
    const date = new Date(now.valueOf() - (points.length - index - 1) * 86400000);
    row.date = date.toLocaleDateString('en-CA', { timeZone: 'Asia/Shanghai', month: '2-digit', day: '2-digit' }).replace('-', '.').replace('/', '.');
  });
  instance = await api('/work/screen-instances', { name, dataKind: 'demo', payload, product });
}
const prefix = deployment.mode === 'standalone' ? '' : '/t/' + tenant;
const receipt = { id: instance.id, name: instance.name, product, origin: url.origin, tenantId: Number(tenant),
  url: url.origin + prefix + (safety?.path||'/report/telecom-screen')+'?instance=' + instance.id,
  managementUrl: url.origin + prefix + '/screen/instances?product='+product, revision: instance.revision, created,
  rows: safety ? {metrics:Object.keys(instance.payload.metrics).length,charts:Object.values(instance.payload.charts).reduce((sum,rows)=>sum+rows.length,0),...Object.fromEntries(productCollections(product).map(c=>[c.key,instance.payload[c.key].length]))} : { metrics: Object.keys(instance.payload.metrics).length, trend: instance.payload.qualityTrend.length,
    categories: instance.payload.issues.length, labels: instance.payload.vipCustomers.length } };
fs.mkdirSync(path.dirname(output), { recursive: true });
fs.writeFileSync(output, JSON.stringify(receipt, null, 2));
console.log(created ? 'Created independent demo dataset.' : 'Kept existing demo unchanged.');
console.log(JSON.stringify(receipt, null, 2));
