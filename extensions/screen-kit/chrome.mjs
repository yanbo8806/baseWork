/** 局部几何与材质分离。无图片、无框架、无遮挡拼缝。 */
const number = value => Math.round(value * 1000) / 1000;
function dimensions(width, height) {
  if (![width, height].every(value => Number.isFinite(value) && value >= 24 && value <= 16384)) {
    throw new Error('边框宽高须在 24–16384 像素之间');
  }
}

/** 将多边形尖角替换为与相邻边相切的二次曲线，保留切角而非矩形 border。 */
export function softPolygon(points, radius = 2) {
  if (!Array.isArray(points) || points.length < 3 || !Number.isFinite(radius) || radius < 0) throw new Error('无效多边形');
  for (const p of points) if (!Array.isArray(p) || p.length !== 2 || !p.every(Number.isFinite)) throw new Error('无效坐标');
  const segments = points.map((current, i) => {
    const before = points[(i + points.length - 1) % points.length], after = points[(i + 1) % points.length];
    const a = Math.hypot(before[0] - current[0], before[1] - current[1]);
    const b = Math.hypot(after[0] - current[0], after[1] - current[1]);
    if (a === 0 || b === 0) throw new Error('相邻顶点不得重合');
    const r = Math.min(radius, a / 2, b / 2);
    return {
      in: [current[0] + (before[0] - current[0]) * r / a, current[1] + (before[1] - current[1]) * r / a],
      out: [current[0] + (after[0] - current[0]) * r / b, current[1] + (after[1] - current[1]) * r / b],
      corner: current,
    };
  });
  const xy = point => point.map(number).join(' ');
  return 'M ' + xy(segments[0].in) + segments.map((segment, i) =>
    (i ? ' L ' + xy(segment.in) : '') + ' Q ' + xy(segment.corner) + ' ' + xy(segment.out)).join('') + ' Z';
}

export function cutCornerPath({ width, height, cut = 11, inset = 1.2, radius = 2.2 }) {
  dimensions(width, height);
  if (![cut, inset, radius].every(Number.isFinite) || cut <= 0 || inset < 0 || radius < 0) throw new Error('无效切角参数');
  const c = Math.min(cut, (Math.min(width, height) - inset * 2) / 3);
  if (c <= 0) throw new Error('边框内缩过大');
  return softPolygon([
    [inset + c, inset], [width - inset - c, inset], [width - inset, inset + c],
    [width - inset, height - inset - c], [width - inset - c, height - inset],
    [inset + c, height - inset], [inset, height - inset - c], [inset, inset + c],
  ], radius);
}

export function ribbonPaths({ width, height, radius = 20 }) {
  dimensions(width, height);
  if (!Number.isFinite(radius) || radius < 1) throw new Error('无效圆角');
  const r = Math.min(radius, height / 3, width / 3), w = number(width), h = number(height);
  const outline = 'M ' + (r + 1) + ' 1.2 H ' + (w - r - 1) + ' Q ' + (w - 1) + ' 1.2 ' + (w - 1) + ' ' + (r + 1) +
    ' V ' + (h - r - 1) + ' Q ' + (w - 1) + ' ' + (h - 1) + ' ' + (w - r - 1) + ' ' + (h - 1) +
    ' H ' + (r + 1) + ' Q 1.2 ' + (h - 1) + ' 1.2 ' + (h - r - 1) + ' V ' + (r + 1) + ' Q 1.2 1.2 ' + (r + 1) + ' 1.2 Z';
  return {
    outline,
    header: 'M 2 62 L 2 ' + (r + 1) + ' Q 2 2 ' + (r + 1) + ' 2 H ' + (w - 24) + ' Q ' + (w - 4) + ' 2 ' + (w - 2) + ' 26 L ' + (w - 2) + ' 46 Q ' + (w - 14) + ' 36 ' + (w - 26) + ' 37 H 24 Z',
    fold: 'M ' + number(w * 0.73) + ' 3 L ' + (w - 21) + ' 12 L ' + (w - 2) + ' 40 L ' + (w - 27) + ' 30 L ' + number(w * 0.82) + ' 21 Z',
    highlight: 'M 1.2 58 V ' + (r + 1) + ' Q 1.2 1.2 ' + (r + 1) + ' 1.2 H ' + number(w * 0.70),
  };
}
