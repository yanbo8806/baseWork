# 验收、构建与交付

只执行当前改动需要的检查。创建技能不需要构建整个平台，也不需要操作真实项目数据库。实际做大屏时，下列检查与 `screenshot-to-web` 的视觉检查结合使用。

## 实现证据

- 当前改动的源码确实编译成功，不用旧 dist 冒充。
- 在真实平台入口或等效的隔离测试宿主中打开，校验 JS/CSS/字体/地图/worker 资源无路径错误；隔离模拟结果标明不是实际平台实测。
- 至少一个 KPI 和一个图表使用接口响应映射；用已知测试响应改变值、缺失值、0 和空列表，验证 UI 随之变化。优先浏览器路由模拟，不为测试擅自改真实订单、设备或客户。
- 独立接口验证记录请求路径、参数、业务 code、字段和单位，不记录 token/password。请求清单确认没有默认访问底座客户/IoT/CRM/ERP/BPM业务端点。HTTP 200 不等于成功。无权限、过期会话、超时/断网有正确可见状态。
- 验证默认私有、同企业显式viewer/editor、不同企业与实例的读取/保存隔离，模拟旧版本保存冲突。验证模块/产品/操作权限撤销、套餐停用与租户到期，同token直访被拒绝。撤回、移除成员和授权失败后清空已加载数据；无会话需登录，改tenantId不能越权。
- 保存后重新载入。GoView 再验证清除测试预览缓存后从后端读回；浏览器保存和服务端保存明确分开。创建测试项目仅在任务授权范围内，记录 ID；清理仅针对本次独立测试产物。
- 全屏、筛选、跳转、地图选中和图层功能按本次需求检查；离开页面后无持续重复请求。

有截图时：实际看图，按原图视口截图、恢复初始交互状态、对比构图和内容。固定大屏复核等比缩放；用户要求自适应时覆盖约定的电脑尺寸并连续 resize。手机仅在明确要求或已有需求中验收，不擅自改成移动端布局。实时数据可使用标明为测试夹具的冻结响应做视觉对比，另做真实取数验证。

## 最小构建入口

以下命令在对应目录执行；缺依赖先查 lockfile 和现有安装方式，不升级核心依赖。PowerShell 环境需要时使用 `npm.cmd` / `pnpm.cmd`。

| 改动 | 目录 | 检查命令 |
| --- | --- | --- |
| PC Vue 页 | `app/yudao-ui-admin-vue3` | `pnpm ts:check`；`node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --mode work` |
| GoView 源码 | `app/yudao-ui-go-view` | `node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --config vite.work.config.ts --mode work` |
| 文旅 | `extensions/tourism-dashboard` | `npm test`；`npm run build` |
| 本技能 | `skills/basework-screen` 或安装目录 | `node --test scripts/bindings.test.mjs`；`node scripts/inspect-project.mjs --project-root PROJECT_ROOT` |

GoView 的普通上游构建配置不是当前 Work 构建配置。文旅 package.json 当前要求 Node >=22.21；以实际 engines 为准。仅改已保存的 GoView 项目 JSON 时，不需要重编整个前端，但仍需在设计器和预览验证。

`scripts/build.ps1 -SkipBackend -SkipH5 -SkipMall` 仍会构建多个前端并生成原模板，不是单屏快速检查；只在确实需要整合构建时用。`scripts/start.ps1` 还包含初始化/迁移，不作为只读诊断工具。编译会更新已被运行 Nginx 挂载的 dist 时，先确认这属于当前任务环境，必要时使用独立输出目录做检查。

## 部署路径

当前 `deploy/compose.full.yaml` 和 `deploy/nginx/full.conf`：

| 构建产物 | 容器路径 | 浏览器入口 |
| --- | --- | --- |
| PC `dist` | `/usr/share/nginx/html` | `/t/{tenantId}/…`，SPA fallback |
| GoView `dist` | `/work-goview` | `/go-view/`，hash 路由 |
| 文旅 `dist` | `/work-tourism` | `/tourism-screen/`，相对静态资源 |

`/admin-api/` 由同源 Nginx 转发已有 Java 服务。不要把本机 48080、开发端口 5199、临时截图服务地址或文件磁盘路径写入待发布前端。当前 8080 仅绑定本机；“可在平台部署”不要求开放公网。

## 现有回归的副作用

可参考根目录 `scripts/test-report-ui.cjs`、`test-report-session-ui.cjs`、`test-tourism-ui.cjs`、`test-project-boundaries-ui.cjs`。运行前读完整脚本并核对当前环境：

- 报表回归会登录、创建/保存/发布测试项目并清理，不是只读；失败路径可能遗留测试项目。
- 会话回归会触发 token 刷新。文旅回归会在其隔离浏览器里改配置。
- 这些脚本默认依赖 `.runtime/qa/node_modules/playwright-core` 和 Edge；没有时复用已安装 `screenshot-to-web` 的工具，不能因旧 README 提到根 `npm run setup` 就假设本仓库存在该命令。
- 文旅 `shot` 等旧脚本仍可能指向原教学仓库的 `packages/img2code`。先核对路径；优先使用通用技能中真实存在的截图工具。
- 没有需要时，不读 `.runtime/*accounts*`，不打印任何本地凭据。

## 完成记录

保存 `reconstruction.json` 和与当前产物对应的验证结果；分别列出 build、visual、data、interaction、session/tenant/owner/instance、persistence、platform-entry、deployment。使用通用1.5从同一记录导出语义分区，关键局部未达标不能被全局指标掩盖。每项用 passed/failed/pending/not-applicable 并附证据或理由。技能脚本单元测试通过不代表目标大屏已上线。

交付说明只写用户需要的内容：可访问入口或源码、数据绑定及可信度、剩余必填配置、实测结果和未完成事项。若没有执行部署，明确“尚未部署”；若只有示例数据，不标为“生产实时”。
