import test from 'node:test';
import assert from 'node:assert/strict';
import { screenModel, referenceModel, formatValue } from '../app/yudao-ui-admin-vue3/src/views/report/telecom/model.mjs';
import { createTelecomDemo, createEmptyTelecomData, validateTelecomData, independentInstancePath } from '../extensions/screen-kit/telecom-data.mjs';
test('业务数据完全独立，平台快照不能被误当为大屏数据', () => {
  assert.throws(() => screenModel({ business: { customers: 3 }, iot: { deviceCount: 5 } }));
  assert.equal(referenceModel().kpis[2].value, 1362);
});
test('改独立指标会同步更新 KPI 和地图统计，不影响另一个实例', () => {
  const a = createTelecomDemo(), b = createTelecomDemo(); a.metrics.oltDevices = 20;
  const value = screenModel(a); assert.equal(value.kpis[2].value, 20); assert.equal(value.mapStats[0].value, 20);
  assert.equal(b.metrics.oltDevices, 1362);
});
test('缺失、零值及无效指标分别处理，禁止注入租户和身份', () => {
  const data = createTelecomDemo(); data.metrics.oltDevices = null; data.metrics.openedToday = 0;
  assert.equal(screenModel(data).kpis[2].value, null); assert.equal(screenModel(data).kpis[3].value, 0);
  assert.equal(formatValue(0), '0'); assert.equal(formatValue(null), '--');
  assert.throws(() => validateTelecomData({ ...data, tenantId: 1 }));
  data.metrics.onlineRate = 101; assert.throws(() => validateTelecomData(data));
  assert.throws(() => independentInstancePath('../1'));
  assert.throws(() => independentInstancePath('/work/dashboard'));
});
test('带无效实例入口只能显示空数据，不回退示例或他人数据', () => {
  const model = screenModel(createEmptyTelecomData());
  assert.ok(model.kpis.every(item => item.value === null));
  assert.deepEqual(model.trendValues, []);
  assert.deepEqual(model.customers, []);
});

test('客户趋势超过参考图范围时纵轴跟随数据，空值不会变成零', () => {
  const data = createTelecomDemo();
  data.qualityTrend = [{ date: '11.08', value: 18000 }, { date: '11.09', value: null }];
  const model = screenModel(data);
  assert.ok(model.trendMax >= 18000);
  assert.deepEqual(model.trendValues, [18000, null]);
  assert.equal(referenceModel().trendMax, 12000);
});
