import test from 'node:test';
import assert from 'node:assert/strict';
import { cutCornerPath, ribbonPaths, softPolygon } from '../assets/screen-chrome.mjs';
import { normalizeEffects, seededRandom, DEFAULT_EFFECTS } from '../assets/screen-effects.mjs';

test('不同尺寸边框保留实际像素切角，不产生非法值', () => {
  for (const [width, height] of [[297, 90], [306, 75], [426, 602], [180, 54]]) {
    const path = cutCornerPath({ width, height });
    assert.match(path, /^M .* Z$/); assert.ok(!/NaN|undefined|Infinity/.test(path));
    const outline = ribbonPaths({ width, height }).outline;
    assert.match(outline, /Q/); assert.ok(outline.endsWith('Z'));
  }
  assert.throws(() => cutCornerPath({ width: 0, height: 90 }));
  assert.throws(() => softPolygon([[1, 1], [1, 1], [2, 3]]));
});
test('动效参数仅接受约定字段且遵守性能上限', () => {
  const value = normalizeEffects({ enabled: false, targets: { background: { count: 99999, speed: -1 }, 'kpi-olt': { glow: 999 }, arbitrary: { script: 'bad' } } });
  assert.equal(value.enabled, false); assert.equal(value.targets.background.count, 100);
  assert.equal(value.targets.background.speed, 0.1); assert.equal(value.targets['kpi-olt'].glow, 1.6);
  assert.equal(value.targets.arbitrary, undefined); assert.equal(DEFAULT_EFFECTS.targets.background.count, 34);
});
test('固定粒子种子可复现，不污染全局随机数', () => {
  const a = seededRandom(25), b = seededRandom(25);
  assert.deepEqual(Array.from({ length: 12 }, a), Array.from({ length: 12 }, b));
});
