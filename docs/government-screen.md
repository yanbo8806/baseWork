# 数字政府独立大屏

数字政府截图已还原为平台 Vue3 页面，使用 ECharts 绘制趋势、圆环和微型图，使用独立 SVG 几何绘制城市场景、建筑、河流、桥梁和交互点位。业务文字、表格与场景均可修改。

## 入口与使用

- 普通版管理：http://localhost:8180/screen/instances?product=government-v1
- SaaS 管理：http://localhost:8080/t/1/screen/instances?product=government-v1
- 产品：`government-v1`；页面：`/report/government-screen`；契约：`work.government-screen.v1`。
- 在「独立客户大屏 → 大屏与数据管理」选择「数字政府」，可创建、维护、预览、发布、撤回、归档及授权成员。新建客户实例不复制演示数据；演示实例名为「数字政府大屏（独立演示）」。
- 数据维护支持标题、指标、趋势、区县、民生服务、运行指标、治理专题、综合摘要、业务点位及研判记录。保存后预览读取服务端数据。保存冲突返回 409，需要重新加载最新版本。
- 页面右下角工具条在鼠标悬停或键盘聚焦后出现，提供数据配置、动效设置、暂停和全屏。场景下方的专题按钮筛选相应业务点位；点击点位、排行、卡片可查看当前实例记录。

## 数据与权限

复用实例、成员、数据集、指标、图表点和研判表。70 号迁移新增六张政府专用关系表，按 `tenant_id + product + instance_id` 隔离，并通过复合外键绑定本实例数据集。

| 表 | 内容 | 演示行数 |
| --- | --- | --- |
| work_screen_gov_district | 区县办件、增长率、示意点位 | 13 |
| work_screen_gov_service | 民生服务与分类占比 | 5 |
| work_screen_gov_operation | 城市运行与治理状态 | 7 |
| work_screen_gov_governance | 巡查、风险、整改、闭环 | 4 |
| work_screen_gov_summary | 底部综合摘要 | 6 |
| work_screen_gov_landmark | 公共服务、教育、生态、能源、预警点位 | 5 |

另有 8 项指标、38 个图表点及 4 条已录入研判。后端从关系表组装响应，JSON 列为同事务兼容镜像。未知数值保留 NULL；页面保留 0、缺失状态与实际运行状态。此屏没有读取底座 CRM、ERP、IoT 或 BPM 业务数据。

接口使用现有 `/admin-api/work/screen-instances`。枚举、列表及权限接口传 `product=government-v1`；创建时明确产品，更新不能更换产品。授权需要套餐中的 `screen:product:government-v1` 与相应 `screen:instance:*` 操作权限，同时验证企业和实例所有者或显式成员。只读成员仅能读取已发布实例；编辑成员可以维护非归档实例；发布和授权由所有者执行。已发布仍需登录。

迁移不自动扩充 SaaS 客户套餐，也不自动灌入数据。本机演示由 `scripts/seed-screen-data.mjs --product government-v1` 显式创建，两版保留各自回执于 `.runtime/government-screen/saas.json` 和 `standalone.json`。普通版沿用已选 screen 模块的管理员权限初始化规则。

## 视觉与数据边界

图中日期、统计值和趋势来自用户截图及独立手工估算，页面标记为演示数据。未连接真实政务统计、监测硬件、视频流或外部同步接口。AI 区域展示已保存的研判记录，不代表实时模型调用。

中央城市为艺术化示意，点位 x/y 为画布百分比；边界为参考图的屏幕锚点，不是咸阳行政边界或测绘 GIS。河道、建筑和桥梁是代码几何；背景纹理与头部装饰的素材说明见 `public/government-screen/assets.json`，地形素材沿用已有出处。客户再分发参考素材前需核对其授权。

标题、卡片、图表和交互位置已按 1672×941 参考校准，并验证 1366×768 与 1920×1080 等比缩放。中央建筑的复杂度、材质、地形质感以及部分图标、字体与参考仍有差异；像素阈值未通过，不能把功能通过称为像素级还原通过。详细分区数据与默认状态截图保存在 `.runtime/government-screen/reconstruction.json` 和 `qa/`。

## 源码、构建与验证

前端：`app/yudao-ui-admin-vue3/src/views/report/government/`，复用 `SafetyScreen.vue` 和 `SafetyDataEditor.vue`；后端：`WorkScreenSafetyStore`、`WorkScreenInstanceService` 与现有访问控制。字段契约在 `extensions/screen-kit/safety-products.json`，独立演示源在 `government-data.mjs`。

源码应用顺序为：平台 → telecom-screen → deployment → safety-screen → government-screen。`app/` 被根仓库忽略，因此修改本屏后运行 `scripts/package-government-sources.py`、`scripts/verify-government-source-patches.py` 保存并验证增量，不将其他本地工作折入早期补丁。启动和构建脚本已接入政府补丁层。

前端构建在该子目录执行：

```powershell
pnpm.cmd ts:check
node --max_old_space_size=8192 node_modules/vite/bin/vite.js build --mode work
```

验证包括：

- `test-government-data.mjs`：独立契约、空数据、NULL/0、非法数据和跨产品拒绝。
- `test-government-migration.py`：临时 MySQL 库验证六张表、复合外键、NULL/0，客户套餐不扩权。
- `test-government-screen-ui.cjs`：两版实际管理入口、创建维护、保存回读、版本冲突、图表更新、点位、专题、动效、缩放和稳定截图。通过 `GOVERNMENT_QA_TARGET=saas` 或 `standalone` 选择部署，专用测试实例在 finally 中归档。
- `test-government-access.py`：只使用已有专用 QA 企业验证所有者、编辑/只读成员、产品权限、撤回、套餐停用与企业到期，并在 finally 中恢复原套餐、角色权限和停用状态。
- `test-government-display-states.cjs`：实际部署页面的键盘选择、全屏、减少动画偏好、静态资源加载；仅在隔离浏览器中模拟服务故障及权限拒绝，验证保留旧值提示与已加载数据清空。
- `verify-government-database.py`：逐字段核对关系表与演示正文，并核对升级前 27 个大屏实例及其成员保留。

本机发行包 `.runtime/standalone/releases/2026.11.09.6` 共用前后端产物，已同步到 SaaS（8080）与普通版（8180）。升级前保存了 SaaS 数据库备份和普通版恢复备份，未把生产客户凭据、数据库快照或当前品牌复制进发行包。

本轮验收：前后端构建及类型检查通过；21 项后端检查、9 项三产品数据契约检查、17 项政府实际权限检查通过；两版各 24 项管理与页面检查，以及 7 项交互/故障状态检查通过。逐字段核对六张政府专用表和共享统计/研判表，确认 27 个既有大屏实例正文、版本和成员授权保留。SaaS 4,379 个前端文件已核对发行包哈希。像素比对单独判定未达阈值，残差不计入功能通过。
