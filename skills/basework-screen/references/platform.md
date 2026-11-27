# 平台接入与保存

以下路径相对本次核实的项目根，基于 2026-11-09 的本地源码。发现不一致时以当前源码为准；不要自动修复或重装无关系统。

数据策略已更新：底座只默认复用工程、认证、权限与部署；每套交付屏使用自己的数据契约和实例。SaaS管理入口为 `/t/{tenantId}/screen/instances`，展示入口 `/t/{tenantId}/report/telecom-screen`；普通版使用相同路由但省略 `/t/{tenantId}`。实例/授权表为 `work_screen_instance`、`work_screen_member`，元信息/指标/图表/列表由四张独立明细表持久化，接口 `/work/screen-instances`，参见 data.md 和 productization.md。下文平台业务API位置只是工程索引，不构成默认取数授权。

消防/地灾新增/report/fire-screen和/report/geology-screen，共用src/views/report/safety/与SafetyDataEditor；管理页通过product参数切换。两个产品新增六张关系明细表，契约在extensions/screen-kit/safety-products.json。源码最终层为safety-screen补丁，不能折入先前telecom或deployment补丁。

## 工程地图

| 职责 | 现有位置 |
| --- | --- |
| 平台前端 | `app/yudao-ui-admin-vue3/`，Vue3 + TypeScript + Element Plus |
| 大屏设计器 | `app/yudao-ui-go-view/`，Vue3 + GoView + ECharts |
| 平台业务接口 | `app/yudao-ui-admin-vue3/src/api/`，请求封装 `src/config/axios/` |
| Work 聚合后端 | `app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/` |
| 项目保存后端 | `app/yudao/yudao-module-report/src/main/java/cn/iocoder/yudao/module/report/` |
| 原有文旅 | `extensions/tourism-dashboard/`；先读该目录 `AGENTS.md` |
| 企业入口与存储隔离 | `extensions/tenant-session/index.ts`、PC `src/tenant/` |
| 静态发布与代理 | `deploy/nginx/full.conf`、`deploy/compose.full.yaml` |
| 构建与源码复现 | `scripts/build.ps1`、`scripts/bootstrap.ps1`、`scripts/export-patches.py`、`upstream-lock.json` |

当前本机地址是 `http://localhost:8080`，不是固定生产域名。平台入口模式为 `/t/{tenantId}/report/go-view`、`/report/templates`、`/report/examples`（后两项也需带 `/t/{tenantId}` 前缀）。租户从已有登录上下文取得，不根据截图中的企业名猜 ID。

## A. GoView：配置优先

先读以下当前文件：

- `app/yudao-ui-go-view/src/work/templates.ts`：模板目录、复制和保存行为。
- `scripts/build-report-templates.py`：现有组件 JSON 示例和三套演示模板的生成源。
- `app/yudao-ui-go-view/src/packages/components/`：实际组件 `config.ts` / `index.vue`。
- `app/yudao-ui-admin-vue3/src/views/report/goview/index.vue` 与 GoView `src/work-entry.ts`：平台嵌入及初始化。

设计对象主结构是 `editCanvasConfig`、`requestGlobalConfig`、`componentList`。节点需要合法的 `chartConfig`、`attr`、`styles`、`status`、`request`、`events`、`option`。复用已存在的组件原型；不要凭印象编造 chartKey/conKey 或把所有图表都标成一种类型。

- 柱/折线等 ECharts 的动态数据通常更新 `option.dataset`，过滤器返回 `{ dimensions, source }`，不是完整 option。特殊组件读其真实更新回调。
- `TextCommon` 动态回调接收标量/字符串；缺失显示 `--`，不能返回整个响应对象。
- 所有组件 ID 唯一；复制后按需要生成新 ID，保留分组和事件引用的一致性。
- 静态预览占位要中性：实时 KPI 初值 `--`，dataset 初值空数组，加载状态可辨。不沿用演示金额到新的实时大屏。

原生项目操作（HTTP 实际前缀 `/admin-api`）：

| 方法 | 相对 API 路径 | 契约 |
| --- | --- | --- |
| GET | `/report/go-view/project/my-page` | 分页结果 `data.list` / `data.total` |
| GET | `/report/go-view/project/get?id=…` | `data.content` 是 JSON 字符串，需解析 |
| POST | `/report/go-view/project/create` | 传名称/封面，返回新 ID；后端默认未发布 |
| PUT | `/report/go-view/project/update` | `content: JSON.stringify(design)`；可更新名称、备注和状态 |

创建、查询和更新分别要求 `report:go-view-project:create/query/update`。不要为技能初始化直接执行这些写操作。实际大屏任务允许创建时，先创建独立草稿，再保存，失败时保留并报告具体项目 ID，不盲目重复创建。

发布枚举：`0` 已发布，`1` 未发布。现有 `createDesign()` 会写 `status: 0`，并写静态演示备注；需要草稿或真实数据时改用明确的保存参数/薄封装，不悄悄复用错误状态。`work:template:` 是当前模板的备注标记；保存为模板生成独立副本。

新内置模板必须接入模板目录和构建源；`operations/mall/iot` 三套文件由 `scripts/build-report-templates.py` 重建，只改生成后的 JSON 会丢失。用户模板可经原生 API 保存而不修改静态模板市场。

“已发布”只是当前项目状态。后端项目读取仍需权限，状态切换不自动提供匿名分享、免登录链接或生产部署。敏感数据屏默认在已登录平台内使用。

## B. 平台 Vue 页面：复杂页面最小接入

优先在 `app/yudao-ui-admin-vue3/src/views/report/` 的既有结构中实现，复用现有ECharts引擎与请求封装。业务数据接该客户独立接口，不默认调用经营快照。先读目标页面的实际写法。

父页面统一获取本实例快照和筛选条件，子图表通过 props/回调展示，避免每块都复制鉴权和定时器。使用现有 request 封装时，路径为 `/work/screen-instances/{id}`，返回值已解包，不再取一次 `.data`，业务正文取 `.payload`。

平台的菜单来自后端；添加 Vue 文件不等于菜单可访问。按当前菜单/租户套餐机制接入，核对组件路径和 `defineOptions` 名称。需要数据库迁移时新增独立迁移，不改已执行的 `deploy/mysql/59…62…sql`；不无条件给所有企业开模块或扩大角色权限。

优先复用 PC 页面以自然继承会话；不是每张复杂大屏都需要新建静态站或新 iframe。

## C. 文旅与独立静态大屏

文旅使用原生 ESM + Vite + ECharts + Three.js + MapLibre，资源和许可见 `ASSETS.md`。不因默认通用技能倾向别的 GIS 引擎就换掉已可用引擎。

- 布局：`src/layout.js`、`src/style.css`、`src/dashboard.css`。
- 业务配置：`public/config/dashboard.json`。
- schema、API、导入导出和存储：`src/config/`。
- 图表、卡片和 GIS：`src/components/`、`src/gis/`。
- 平台入口：PC `src/views/report/examples/index.vue`；当前静态路径 `/tourism-screen/`。

该入口 iframe 目前只传 tenantId，没有发送 GoView 的会话消息。`src/config/tenant.js` 仅决定本地缓存前缀。不能宣称复制这两处就拥有平台登录或私有数据权限。

只修改文旅视觉/公开示例时沿用现有结构。新业务大屏先考虑平台 Vue；必须独立静态页且需要私有 API 时，在任务范围内实现并测试安全的同源会话接入，或明确需要后续接入。桥接校验 origin、source、tenant；凭据留在内存/既有受控会话存储，不从父页 localStorage 随意搜 token，不发送 `postMessage('*')`。

新静态子应用没有自动部署注册机制。确需新增时同步检查 Vite base、构建脚本、Compose 只读挂载、Nginx 子路径和平台入口；只增加一个 dist 目录不足以平台可用。不要覆盖 `/tourism-screen/` 来上线另一张独立大屏。

## 同源会话与源码持久化

GoView 已有链路：PC 父页校验 origin/source/tenant → `work.goview.session` → `src/work-entry.ts` → 按租户 sessionStorage → Axios 刷新/重放。保留 `visit-tenant-id` 的受权访问行为。独立窗口无会话时应回到企业入口，不能把管理员 token 放入分享 URL。

`app/` 是忽略的上游子仓库目录；版本化结果依赖 `patches/*-work.patch` 和 `upstream-lock.json`。修改后若需更新补丁，先看根仓库和目标子仓库 diff：

```powershell
python scripts/export-patches.py --only frontend goview
```

这会导出选中子仓库相对锁定版本的全部本地变更，不只是本任务。只有其差异确实属于本次交付/已授权保存时才执行；不能把用户无关工作偷偷打包或覆盖既有补丁。不适合执行时单独交付本任务补丁并说明复现步骤。不自动 commit、push 或重置用户工作。
