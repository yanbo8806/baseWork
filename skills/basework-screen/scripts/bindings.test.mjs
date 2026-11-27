import test from 'node:test';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import {
  createWorkGlobalConfig, createWorkRequest, createIndependentScreenRequest, bindWorkComponent, createFieldFilter, createDatasetFilter,
} from '../assets/basework-bindings.mjs';
import { inspectProject } from './inspect-project.mjs';

const runFilter = (body, data) => new Function('data', 'res', body)(data, { code: 0, data });

test('独立实例构建器不会回退到底座数据，正文从payload映射', () => {
  const request = createIndependentScreenRequest({ instanceId: '82b884dd-bd42-4d45-9ab4-d838932e0497' });
  assert.equal(request.requestUrl, '/work/screen-instances/82b884dd-bd42-4d45-9ab4-d838932e0497');
  assert.deepEqual(request.requestParams.Header, {});
  assert.equal(runFilter(createFieldFilter('payload.metrics.oltDevices'), { payload: { metrics: { oltDevices: 19 } } }), 19);
  for (const instanceId of ['1', '/work/dashboard', '../other', undefined]) assert.throws(() => createIndependentScreenRequest({ instanceId }));
});

test('默认请求使用模块路径和原生枚举，不存认证头或租户', () => {
  const request = createWorkRequest({ endpoint: '/work/dashboard' });
  assert.equal(request.requestDataType, 1);
  assert.equal(request.requestHttpType, 'get');
  assert.equal(request.requestUrl, '/work/dashboard');
  assert.equal(request.requestInterval, 60);
  assert.equal(request.requestContentType, 0);
  assert.deepEqual(request.requestParams.Header, {});
  assert.deepEqual(request.requestParams.Params, {});
  assert.equal(createWorkGlobalConfig().requestOriginUrl, '');
});

test('不允许重复 API 前缀、外部地址和 URL 表达式', () => {
  for (const endpoint of ['/admin-api/work/dashboard', 'https://example.com/work/dashboard',
    '//example.com/work/dashboard', '/work/dashboard?tenantId=1', '/work/../dashboard', '/work/$' + '{secret}']) {
    assert.throws(() => createWorkRequest({ endpoint }));
  }
});

test('请求周期为关闭或合理区间，参数数组深复制', () => {
  assert.equal(createWorkRequest({ endpoint: '/work/dashboard', refreshSeconds: 0 }).requestInterval, 0);
  for (const refreshSeconds of [-1, 1, 4, 5.5, 86401, NaN]) {
    assert.throws(() => createWorkRequest({ endpoint: '/work/dashboard', refreshSeconds }));
  }
  const params = { times: ['2026-10-01 00:00:00', '2026-10-31 23:59:59'], pageNo: 1 };
  const request = createWorkRequest({ endpoint: '/statistics/trade/list', params });
  params.times[0] = 'changed';
  assert.equal(request.requestParams.Params.times[0], '2026-10-01 00:00:00');
});

test('配置不能包含认证、租户覆盖或 javascript 参数', () => {
  for (const key of ['Authorization', 'tenant-id', 'tenantId', 'visitTenantId', 'token', 'access_token', 'apiKey']) {
    assert.throws(() => createWorkRequest({ endpoint: '/work/dashboard', params: { [key]: 'secret' } }));
  }
  assert.throws(() => createWorkRequest({ endpoint: '/work/dashboard', params: { query: 'javascript:return 1' } }));
  assert.throws(() => createWorkRequest({ endpoint: '/work/dashboard', params: { query: 'Bearer example' } }));
  assert.throws(() => createWorkRequest({ endpoint: '/work/dashboard', params: { bad: {} } }));
  assert.throws(() => createWorkRequest({ endpoint: '/work/dashboard', params: JSON.parse('{"__proto__":"x"}') }));
});

test('组件绑定不改变原组件、位置或嵌套样式', () => {
  const original = { id: 'kpi-1', chartConfig: { key: 'TextCommon' }, option: { dataset: '--' }, attr: { x: 42 }, request: { requestDataType: 0 } };
  const bound = bindWorkComponent(original, { endpoint: '/work/dashboard', filter: createFieldFilter('customers') });
  assert.equal(bound.id, original.id);
  assert.deepEqual(bound.attr, original.attr);
  bound.attr.x = 100;
  assert.equal(original.attr.x, 42);
  assert.equal(original.request.requestDataType, 0);
  assert.equal(runFilter(bound.filter, { customers: 7 }), 7);
});

test('标量映射保留 0 和 false，缺失及非标量显示缺失提示', () => {
  const filter = createFieldFilter('value.count');
  assert.equal(runFilter(filter, { value: { count: 0 } }), 0);
  assert.equal(runFilter(filter, { value: { count: false } }), false);
  assert.equal(runFilter(filter, { value: { count: '123' } }), '123');
  for (const count of [null, undefined, '', {}, NaN, Infinity]) {
    assert.equal(runFilter(filter, { value: { count } }), '--');
  }
  assert.equal(runFilter(filter, {}), '--');
});

test('数据路径防表达式和原型访问，提示文字安全序列化', () => {
  for (const key of ['__proto__.x', 'a.constructor', 'prototype', 'value[0]', 'value;return 1', '']) {
    assert.throws(() => createFieldFilter(key));
  }
  assert.equal(runFilter(createFieldFilter('customers', { fallback: '"; return 99; //' }), {}), '"; return 99; //');
  assert.equal(runFilter(createFieldFilter('customers'), Object.create({ customers: 99 })), '--');
});

test('趋势映射返回真实 dataset，单位换算和零值正确', () => {
  const filter = createDatasetFilter('trend', [
    { name: '月份', field: 'month' },
    { name: '金额（万元）', field: 'amount', type: 'number', scale: 0.0001 },
  ]);
  assert.deepEqual(runFilter(filter, { trend: [
    { month: '2026-10', amount: 10000 }, { month: '2026-11', amount: 0 },
  ] }), { dimensions: ['月份', '金额（万元）'], source: [['2026-10', 1], ['2026-11', 0]] });
});

test('坏数值保留为空，空列表不被替换为演示数据', () => {
  const filter = createDatasetFilter('', [
    { name: '类别', field: 'label' }, { name: '数值', field: 'value', type: 'number' },
  ]);
  assert.deepEqual(runFilter(filter, []), { dimensions: ['类别', '数值'], source: [] });
  const source = runFilter(filter, [
    { label: 'A', value: null }, { label: 'B', value: '' }, { label: 'C', value: 'oops' },
    { label: 'D', value: false }, { label: 'E', value: '2.5' }, { label: 'F', value: 0 },
  ]).source;
  assert.deepEqual(source, [['A', null], ['B', null], ['C', null], ['D', null], ['E', 2.5], ['F', 0]]);
  assert.throws(() => runFilter(filter, { unexpected: true }));
});

test('错误列定义拒绝，数组数据本身不能执行代码', () => {
  assert.throws(() => createDatasetFilter('trend', [{ name: '只有一列', field: 'x' }]));
  assert.throws(() => createDatasetFilter('trend', [{ name: '重复', field: 'x' }, { name: '重复', field: 'y' }]));
  assert.throws(() => createDatasetFilter('trend', [{ name: 'x', field: 'x' }, { name: 'y', field: 'y', type: 'number', scale: NaN }]));
  const filter = createDatasetFilter('rows', [{ name: '文字', field: 'text' }, { name: '数量', field: 'count', type: 'number' }]);
  assert.deepEqual(runFilter(filter, { rows: [{ text: 'javascript:throw new Error()', count: 3 }] }).source, [['javascript:throw new Error()', 3]]);
});

test('自检对非项目目录 fail closed 且不提供平台入口', () => {
  const report = inspectProject(fileURLToPath(new URL('../assets/', import.meta.url)));
  assert.equal(report.identity, 'mismatch');
  assert.deepEqual(report.entries, {});
  assert.ok(report.warnings.length > 0);
});
