/** 售卖大屏的独立业务契约；不引用平台客户、IoT、CRM、ERP 或 BPM 数据。 */
export const TELECOM_SCHEMA = 'work.telecom-screen.v1';
const metricKeys = ['broadbandUsersWan','broadbandChange','enterpriseLines','enterpriseChange','oltDevices','onlineRate','openedToday','faultsToday','faultChange','satisfaction','satisfactionChange','ponUtilization','opticalIssues','offlineOnu','repairTimeliness','coreRooms','keyCustomers','slaRate','lineAlarms','monthlyTarget','accepted','confirmed','implemented','received','assigned','processing','closed','overdue','responseMinutes','repairHours'];
const percentKeys = new Set(['onlineRate','satisfaction','ponUtilization','repairTimeliness','slaRate']);
const changeKeys = new Set(['broadbandChange','enterpriseChange','faultChange','satisfactionChange']);

export function createTelecomDemo() {
  return {
    schema: TELECOM_SCHEMA,
    meta: { title: '咸阳客响中心综合运营指挥平台', subtitle: '家宽畅通 · 专线可靠 · 工单高效 · 客户满意', dataLabel: '独立演示数据 · 非生产统计', updatedAt: '2026-10-07T14:28:36+08:00' },
    metrics: { broadbandUsersWan: 134.6, broadbandChange: 3.2, enterpriseLines: 12860, enterpriseChange: 6.8, oltDevices: 1362, onlineRate: 99.92, openedToday: 1286, faultsToday: 327, faultChange: -18.6, satisfaction: 98.63, satisfactionChange: .41,
      ponUtilization: 76.3, opticalIssues: 512, offlineOnu: 386, repairTimeliness: 99.15, coreRooms: 28, keyCustomers: 327, slaRate: 99.76, lineAlarms: 28,
      monthlyTarget: 1500, accepted: 1526, confirmed: 1492, implemented: 1286, received: 1626, assigned: 1598, processing: 327, closed: 1515, overdue: 28, responseMinutes: 12.6, repairHours: 2.8 },
    qualityTrend: [{ date: '10.01', value: 10800 }, { date: '10.02', value: 9200 }, { date: '10.03', value: 7500 }, { date: '10.04', value: 7000 }, { date: '10.05', value: 6500 }, { date: '10.06', value: 6200 }, { date: '10.07', value: 5400 }],
    issues: [{ name: '上网质量（卡慢）', value: 42.6 }, { name: '网络中断（断网）', value: 23.9 }, { name: '速率不达标', value: 15.2 }, { name: 'Wi-Fi覆盖问题', value: 10.4 }, { name: '其他', value: 7.9 }],
    vipCustomers: ['党政机关', '医疗机构', '教育系统'],
  };
}
export function createEmptyTelecomData() {
  const data = createTelecomDemo();
  for (const key of Object.keys(data.metrics)) data.metrics[key] = null;
  data.qualityTrend = []; data.issues = []; data.vipCustomers = [];
  data.meta.dataLabel = '独立实例数据尚未加载';
  return data;
}
function keys(object, allowed, label) {
  if (!object || typeof object !== 'object' || Array.isArray(object)) throw new Error(label + ' 必须为对象');
  if (Object.keys(object).some(key => !allowed.includes(key))) throw new Error(label + ' 包含未知字段');
}
function text(value, max, label) { if (typeof value !== 'string' || !value.trim() || value.length > max) throw new Error(label + ' 需要非空文本，最多 ' + max + ' 字'); }
function scalar(value, min, max, label) { if (value !== null && (typeof value !== 'number' || !Number.isFinite(value) || value < min || value > max)) throw new Error(label + ' 超出有效数值范围'); }
export function validateTelecomData(input) {
  keys(input, ['schema','meta','metrics','qualityTrend','issues','vipCustomers'], '数据');
  if (input.schema !== TELECOM_SCHEMA) throw new Error('不支持的数据版本');
  keys(input.meta, ['title','subtitle','dataLabel','updatedAt'], 'meta');
  for (const field of ['title','subtitle','dataLabel']) text(input.meta[field], 120, field);
  text(input.meta.updatedAt, 50, '更新时间');
  if (!/^\d{4}-\d{2}-\d{2}T.+(?:Z|[+-]\d{2}:\d{2})$/.test(input.meta.updatedAt) || !Number.isFinite(Date.parse(input.meta.updatedAt))) throw new Error('更新时间必须为带时区的 ISO 日期');
  keys(input.metrics, metricKeys, 'metrics');
  for (const field of metricKeys) {
    if (!Object.hasOwn(input.metrics, field)) throw new Error('缺少指标 ' + field);
    scalar(input.metrics[field], changeKeys.has(field) ? -100000 : 0, percentKeys.has(field) ? 100 : 1e12, field);
  }
  for (const [field, itemKey, maxLength] of [['qualityTrend','date',90],['issues','name',12]]) {
    if (!Array.isArray(input[field]) || input[field].length > maxLength) throw new Error(field + ' 必须为有效数组');
    for (const row of input[field]) { keys(row, [itemKey,'value'], field); text(row[itemKey], 60, itemKey); scalar(row.value, 0, field === 'issues' ? 100 : 1e12, field + '.value'); }
  }
  if (!Array.isArray(input.vipCustomers) || input.vipCustomers.length > 3) throw new Error('VIP 客户最多三项');
  for (const name of input.vipCustomers) text(name, 60, 'VIP 客户');
  // 输入可能是 Vue 响应式代理；已验证为 JSON 数据后返回普通对象。
  return JSON.parse(JSON.stringify(input));
}

export function independentInstancePath(id) {
  if (typeof id !== 'string' || !/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i.test(id)) throw new Error('大屏实例编号无效');
  return '/work/screen-instances/' + id;
}
