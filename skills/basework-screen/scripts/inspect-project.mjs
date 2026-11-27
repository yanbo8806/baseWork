import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

/** 只读取公开工程结构和源码契约，不读取 .env、账户文件或浏览器会话。 */
export function inspectProject(projectRoot) {
  if (typeof projectRoot !== 'string' || !projectRoot.trim()) throw new Error('必须提供项目根目录');
  const root = path.resolve(projectRoot);
  const exists = relative => fs.existsSync(path.join(root, relative));
  const read = relative => {
    try { return fs.readFileSync(path.join(root, relative), 'utf8'); } catch { return ''; }
  };
  let lock;
  try { lock = JSON.parse(read('upstream-lock.json')); } catch { lock = null; }
  const identity = Boolean(lock?.frontend?.path === 'app/yudao-ui-admin-vue3' &&
    lock?.goview?.path === 'app/yudao-ui-go-view' && exists('scripts/build.ps1') && exists('deploy/nginx/full.conf'));
  const modules = {
    pc: exists('app/yudao-ui-admin-vue3/src/config/axios/index.ts'),
    goview: exists('app/yudao-ui-go-view/src/work-entry.ts'),
    backend: exists('app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkController.java'),
    tourism: exists('extensions/tourism-dashboard/src/config/api.js'),
    independentScreens: exists('app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkScreenInstanceController.java'),
    screenManagement: exists('app/yudao-ui-admin-vue3/src/views/screen/instances/index.vue'),
  };
  const http = read('app/yudao-ui-go-view/src/settings/httpSetting.ts');
  const axios = read('app/yudao-ui-go-view/src/api/axios.ts');
  const warnings = [];
  if (!identity) warnings.push('项目标识不匹配：不要将此技能写入其他平台。');
  for (const [name, available] of Object.entries(modules)) {
    if (!available) warnings.push('缺少 ' + name + ' 源码：只能完成有证据支持的部分，不能声称该入口可用。');
  }
  const contracts = {
    nativeApiPrefix: /axiosPre\s*=\s*['"]\/admin-api['"]/.test(http),
    goviewSameOriginGuard: /target\.origin\s*===\s*location\.origin/.test(axios) &&
      /target\.pathname\.startsWith\(['"]\/admin-api\/['"]\)/.test(axios),
    goViewWorkBuild: exists('app/yudao-ui-go-view/vite.work.config.ts'),
    tourismLocalPersistence: read('extensions/tourism-dashboard/src/config/store.js').includes('本浏览器'),
  };
  if (modules.goview && !contracts.nativeApiPrefix) warnings.push('GoView API 前缀已变化：重新核对请求拼接规则。');
  if (modules.goview && !contracts.goviewSameOriginGuard) warnings.push('未识别到已知同源保护实现：检查当前 Axios，不依据静态检查推断安全。');
  const manifest = relative => {
    try {
      const parsed = JSON.parse(read(relative));
      return { engines: parsed.engines ?? {}, scripts: Object.keys(parsed.scripts ?? {}) };
    } catch { return null; }
  };
  return {
    projectRoot: root,
    identity: identity ? 'basework' : 'mismatch',
    modules,
    contracts,
    runtimeHints: { tourism: manifest('extensions/tourism-dashboard/package.json') },
    entries: identity ? {
      designer: '/t/{tenantId}/report/go-view',
      templates: '/t/{tenantId}/report/templates',
      tourism: '/t/{tenantId}/report/examples',
      independentTelecom: '/t/{tenantId}/report/telecom-screen',
      screenManagement: '/t/{tenantId}/screen/instances',
    } : {},
    sourcePersistence: read('.gitignore').split(/\r?\n/).some(line => line.trim() === 'app/')
      ? 'app/ 已忽略；检查子仓库与 patches 的保存方式' : '核对当前仓库追踪规则',
    warnings,
    verification: '仅静态源码检查；未登录、未发业务请求、未构建或部署。',
  };
}

const main = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (main) {
  try {
    const args = process.argv.slice(2);
    if (args.length !== 2 || args[0] !== '--project-root') throw new Error('用法: node inspect-project.mjs --project-root PROJECT_ROOT');
    const report = inspectProject(args[1]);
    console.log(JSON.stringify(report, null, 2));
    if (report.identity !== 'basework') process.exitCode = 2;
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
