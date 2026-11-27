/** 所有装饰参数以稳定目标 ID 管理，后续聊天改某组件时不必重写业务页面。 */
export const DEFAULT_EFFECTS = Object.freeze({
  enabled: true,
  targets: {
    background: { enabled: true, count: 34, speed: 0.35, opacity: 0.35 },
    'kpi-olt': { enabled: true, glow: 0.9, sweep: true, duration: 7 },
    'business-map': { enabled: true, duration: 4.5, rings: true },
    'ai-core': { enabled: true, duration: 14 },
  },
});
const limits = {
  background: { count: [0, 100], speed: [0.1, 2], opacity: [0, 0.8] },
  'kpi-olt': { glow: [0, 1.6], duration: [2, 20] },
  'business-map': { duration: [1, 20] },
  'ai-core': { duration: [4, 40] },
};
export function normalizeEffects(value) {
  const result = structuredClone(DEFAULT_EFFECTS);
  if (!value || typeof value !== 'object') return result;
  if (typeof value.enabled === 'boolean') result.enabled = value.enabled;
  for (const [target, defaults] of Object.entries(result.targets)) {
    const source = value.targets?.[target];
    if (!source || typeof source !== 'object') continue;
    for (const key of Object.keys(defaults)) {
      if (typeof defaults[key] === 'boolean') {
        if (typeof source[key] === 'boolean') defaults[key] = source[key];
      } else if (Number.isFinite(source[key])) {
        const [min, max] = limits[target][key];
        defaults[key] = Math.max(min, Math.min(max, source[key]));
        if (key === 'count') defaults[key] = Math.round(defaults[key]);
      }
    }
  }
  return result;
}

/** 固定随机种子用于装饰排布，不能作为业务数值。 */
export function seededRandom(seed = 20261107) {
  let state = seed >>> 0;
  return () => { state = (Math.imul(state, 1664525) + 1013904223) >>> 0; return state / 4294967296; };
}
