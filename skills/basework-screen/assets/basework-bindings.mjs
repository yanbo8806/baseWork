/** GoView 原生数据绑定的纯构建器；不发请求、不保存项目、不处理登录凭据。 */
const blockedKeys = new Set(['__proto__', 'prototype', 'constructor']);
const credentialKeys = new Set([
  'authorization', 'cookie', 'token', 'accesstoken', 'refreshtoken', 'apikey',
  'password', 'secret', 'tenantid', 'visittenantid',
]);

function fieldParts(path, allowRoot = false) {
  if (allowRoot && path === '') return [];
  if (typeof path !== 'string' || !path || path.length > 200) throw new Error('字段路径不能为空或超过 200 字符');
  const parts = path.split('.');
  if (parts.some(part => !/^[A-Za-z_][A-Za-z0-9_]*$/.test(part) || blockedKeys.has(part))) {
    throw new Error('字段路径只能是安全的点分隔字段名，不能是表达式');
  }
  return parts;
}

function assertBusinessEndpoint(endpoint) {
  if (typeof endpoint !== 'string' || !/^\/(?:work|iot|statistics|crm|erp|bpm|system|report)\/[A-Za-z0-9/_-]+$/.test(endpoint)) {
    throw new Error('填写已核实的模块相对路径，如 /work/dashboard；不含域名、/admin-api、查询串或表达式');
  }
  return endpoint;
}

function intervalSeconds(value) {
  if (!Number.isInteger(value) || value < 0 || value > 86400 || (value > 0 && value < 5)) {
    throw new Error('刷新周期须为 0（关闭）或 5–86400 秒的整数');
  }
  return value;
}

function queryParams(params) {
  if (!params || Object.getPrototypeOf(params) !== Object.prototype) throw new Error('params 必须是普通对象');
  const result = {};
  for (const [key, value] of Object.entries(params)) {
    const normalized = key.toLowerCase().replace(/[-_]/g, '');
    if (!/^[A-Za-z_][A-Za-z0-9_]*(?:\[\])?$/.test(key) || blockedKeys.has(key) || credentialKeys.has(normalized.replace(/\[\]$/, ''))) {
      throw new Error('查询参数不得包含凭据、租户覆盖或不安全字段');
    }
    const values = Array.isArray(value) ? value : [value];
    if (values.some(item => !['string', 'number', 'boolean'].includes(typeof item) ||
      (typeof item === 'number' && !Number.isFinite(item)) ||
      (typeof item === 'string' && /^\s*(?:javascript:|bearer\s)/i.test(item)))) {
      throw new Error('查询参数仅支持普通标量或标量数组，不允许动态代码或 Bearer 凭据');
    }
    result[key] = structuredClone(value);
  }
  return result;
}

function requestParams(params = {}) {
  return {
    Body: { 'form-data': {}, 'x-www-form-urlencoded': {}, json: '', xml: '' },
    Header: {},
    Params: queryParams(params),
  };
}

/** 仅用于全新的原生接口项目；不盲目覆盖已有项目的全局配置。 */
export function createWorkGlobalConfig({ refreshSeconds = 60 } = {}) {
  return {
    requestOriginUrl: '',
    requestDataPond: [],
    requestInterval: intervalSeconds(refreshSeconds),
    requestIntervalUnit: 'second',
    requestParams: requestParams(),
  };
}

/** 兼容用户明确选用的底座业务接口；新交付屏默认用 createIndependentScreenRequest。 */
export function createWorkRequest({ endpoint, params = {}, refreshSeconds = 60 } = {}) {
  return {
    requestDataType: 1,
    requestHttpType: 'get',
    requestUrl: assertBusinessEndpoint(endpoint),
    requestInterval: intervalSeconds(refreshSeconds),
    requestIntervalUnit: 'second',
    requestContentType: 0,
    requestParamsBodyType: 'none',
    requestSQLContent: { sql: '' },
    requestParams: requestParams(params),
  };
}

/** 客户独立实例接口；不读取平台CRM/ERP/IoT数据。filter 从 payload 取业务字段。 */
export function createIndependentScreenRequest({ instanceId, refreshSeconds = 60 } = {}) {
  if (typeof instanceId !== 'string' || !/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/i.test(instanceId)) {
    throw new Error('请提供独立大屏实例 UUID，不能传业务接口路径或租户覆盖');
  }
  return createWorkRequest({ endpoint: '/work/screen-instances/' + instanceId, refreshSeconds });
}

/** 返回副本，保留组件 ID/位置/样式；调用方负责初值、全局路径和真实回调的匹配。 */
export function bindWorkComponent(component, { endpoint, params, refreshSeconds, filter } = {}) {
  if (!component || typeof component !== 'object' || !component.id || !component.chartConfig || !component.option) {
    throw new Error('请传入项目中已有的合法 GoView 组件');
  }
  if (typeof filter !== 'string' || !filter.trim()) throw new Error('请提供经过核实的字段映射函数体');
  return {
    ...structuredClone(component),
    request: createWorkRequest({ endpoint, params, refreshSeconds }),
    filter,
  };
}

const readValueSource = [
  'const read = (root, parts) => parts.reduce((value, key) =>',
  '  value != null && Object.prototype.hasOwnProperty.call(value, key) ? value[key] : undefined, root);',
].join('\n');
const numericSource = [
  'const numeric = value => {',
  "  if (typeof value !== 'number' && typeof value !== 'string') return null;",
  "  if (typeof value === 'string' && !value.trim()) return null;",
  '  const number = Number(value);',
  '  return Number.isFinite(number) ? number : null;',
  '};',
].join('\n');

/** 原生组件过滤器的 data 已解包；零值保留，null/缺字段不冒充零。 */
export function createFieldFilter(path, { fallback = '--' } = {}) {
  if (typeof fallback !== 'string') throw new Error('缺失提示必须是字符串');
  const parts = fieldParts(path);
  return [
    readValueSource,
    'const value = read(data, ' + JSON.stringify(parts) + ');',
    "if (value == null || value === '') return " + JSON.stringify(fallback) + ';',
    "if (typeof value === 'number') return Number.isFinite(value) ? value : " + JSON.stringify(fallback) + ';',
    "return typeof value === 'string' || typeof value === 'boolean' ? value : " + JSON.stringify(fallback) + ';',
  ].join('\n');
}

/** 返回 ECharts dataset；乘数只由已确认的单位换算决定。 */
export function createDatasetFilter(rowsPath, columns) {
  const parts = fieldParts(rowsPath, true);
  if (!Array.isArray(columns) || columns.length < 2) throw new Error('dataset 至少需要两列');
  const names = new Set();
  const mapping = columns.map(column => {
    if (!column || typeof column.name !== 'string' || !column.name.trim() || names.has(column.name)) {
      throw new Error('列名必须非空且唯一');
    }
    names.add(column.name);
    const type = column.type ?? 'text';
    if (!['text', 'number'].includes(type)) throw new Error('列类型只能为 text 或 number');
    const scale = column.scale ?? 1;
    if (!Number.isFinite(scale) || scale <= 0 || (type !== 'number' && column.scale != null)) {
      throw new Error('scale 只能是数值列的正数单位换算系数');
    }
    return { name: column.name, parts: fieldParts(column.field), type, scale };
  });
  return [
    readValueSource,
    numericSource,
    'const rows = read(data, ' + JSON.stringify(parts) + ');',
    'const columns = ' + JSON.stringify(mapping) + ';',
    "if (rows != null && !Array.isArray(rows)) throw new Error('返回的明细不是数组，请核对字段路径');",
    'const source = (rows || []).map(row => columns.map(column => {',
    '  const value = read(row, column.parts);',
    "  if (column.type === 'number') {",
    '    const number = numeric(value);',
    '    const scaled = number === null ? null : number * column.scale;',
    '    return scaled === null || !Number.isFinite(scaled) ? null : scaled;',
    '  }',
    "  return typeof value === 'string' || typeof value === 'number' ? String(value) : '';",
    '}));',
    'return { dimensions: columns.map(column => column.name), source };',
  ].join('\n');
}
