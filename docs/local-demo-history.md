# Work工作台（本机演示历史记录）

本文件保留公开源码整理前的本机演示记录。文中 localhost、局域网/穿透入口、账号位置、截图和交付包路径仅对应原开发环境，不是公共在线服务；最新项目说明见根目录 README.md。原根目录相对链接应按仓库根目录解析。

2026-11-25：[开发与数据分析一体机首期演示](docs/appliance-phase1-delivery-20261125.md)已接入 AMIS 可视化台账、CloudBeaver 数据库工具、Superset 仪表盘和本地调研报告。入口 http://localhost:8080/t/1/workspace/home ，支持原平台登录、Word/Excel/PDF 导出；25 个独立账号短时混合测试结果与正式交付边界见说明。

2026-11-23：[Work AI 双版本演示](docs/maxkb-demo-delivery.md)已增加独立 AI 应用工作台和平台集成版，提供真实知识问答、经营查询、客户跟进草稿确认及 AI1 调用 MaxKB。[可视化搭建已复用平台登录](docs/maxkb-sso.md)，无需二次输入账号密码。独立入口 http://localhost:8188/work-demo/ ，平台入口 http://localhost:8080/t/1/ai-studio/apps 。

2026-11-20继续迭代：[管材拓展演示](docs/pipe-erp-advanced-demo.md)提供二维码、知识资料、本地语音客户跟进、辅助排产与设备采集，入口为 [应用拓展中心](http://localhost:8190/pipe/advanced)。

2026-11-20：[管材制造 ERP 一期](docs/pipe-erp-delivery.md)新增行业工作台、生产质量计件、培训、采购设备与企业微信适配。独立安装包、岗位设置、真实对接边界见手册；本机验收结果见 [验证记录](docs/pipe-erp-verification.md)。

2026-11-10：[数字政府独立大屏](docs/government-screen.md)已接入独立数据管理，SaaS 和普通版均可预览、维护、发布和授权成员。采用 Vue、ECharts 与可交互艺术化城市场景，内置明确标记的独立演示数据。

2026-11-03：[商城体验已优化](http://localhost:8080/mall/?tenantId=164)，支持宽屏/手机、收藏和订单筛选；[小米OCR资料整理](http://localhost:8080/t/1/ai1/ocr)已接入本机Xiaomi-OCR-0 0.8B，支持图片/PDF转Markdown、表格CSV、字段提取与图片问答。详见 [使用及模型边界](docs/xiaomi-ocr.md)。

报表/大屏与消费者商城已补齐：[经营明细报表](http://localhost:8080/t/1/report/center)、[大屏模板](http://localhost:8080/t/1/report/templates)、[原文旅大屏](http://localhost:8080/t/1/report/examples)、[A企业商城 H5](http://localhost:8080/mall/?tenantId=164)。每店新增 24 款商品与双规格，支持原生购物车、结算、订单及后台同步，演示不付款。入口、账号位置和操作步骤见 [报表与商城演示](docs/report-mall-demo.md)。

2026-11-02：原生全模块基座与 A/B/C 租户裁剪演示已接通，进入 [基座能力](http://localhost:8080/t/1/system/capabilities) 查看；配置与当前可运行边界见 [模块启用与租户套餐](docs/module-enablement.md)。下方首版范围描述保留历史背景。

企业业务平台，基于芋道 JDK 17 开源底座、Vue 3 管理后台与独立 uni-app H5。当前已交付原生 AI1 / IoT 丰富演示版，测试入口与步骤见 [本版交付说明](docs/native-delivery.md)。

面向领导与客户的 **20–30 分钟完整演示**：见 [基座能力盘点与 25 分钟操作脚本](docs/comprehensive-demo.md)。含当前可展示能力、尚缺案例、未启用模块和本机实查结果。

最新更新：专家和报告已接 DeepSeek；总览归入唯一的 AI / 物联中心；摄像头连续实时播放，演示与设备 404 已修复。见 [模型、导航与视频更新](docs/centers-model-video-update.md)。

真实服务助手已接入：**综合助手、出行秘书、合作方尽调专家**。在「AI 智能中心 → 工具与服务接入」填写百度地图 AK / 企查查智能体 API Key，测试连接后启用即可。时间 MCP 无需 Key，可直接体验；对话可展开实际 MCP / Skill 调用记录。配置和验证范围见 [MCP 助手说明](docs/mcp-assistants.md)。

## 打开与启动

- 入口：<http://localhost:8080>
- 企业名称：`Work演示企业`
- 管理员：`admin`；业务演示账号：`workdemo`
- 随机密码只保存在本机 `.runtime/demo-accounts.json`，不提交源码，不写入前端。
- 已构建的当前工作区：双击 `start.cmd`，或运行 `powershell -ExecutionPolicy Bypass -File scripts/start.ps1`。
- 停止：双击 `stop.cmd`。数据库、上传的品牌图片和品牌历史仍保留。
- 重新编译并启动：`powershell -ExecutionPolicy Bypass -File scripts/start.ps1 -Build`。

Docker Desktop 需要处于运行状态。首次从源代码构建需要 JDK 17、Maven 3.8+、Node 20.19+、pnpm 10、Python 3。详细说明见 [部署说明](docs/deployment.md)。

若只克隆本项目根仓库而没有 `app/`，先执行 `scripts/bootstrap.ps1`，它根据 `upstream-lock.json` 拉取固定上游提交并应用 `patches/` 中的 Work 源码补丁。可传 `-Proxy http://127.0.0.1:61500`。现有本机源码会保留，不被重复初始化覆盖。

## 当前可用

DeepSeek Harness 研发协作专家已可演示：进入 http://localhost:8080/t/1/ai1/research ，选择“会议出发时间算错”或“客户 CSV 导出异常”，查看真实修改、测试和本地补丁。现场步骤见 [Harness 演示说明](docs/harness-demo.md)。

租户演示已就绪：星河科技、青禾制造各自拥有独立名称、Logo、主题、账号和客户数据。系统品牌在“平台管理 → 品牌管理”修改；租户列表可直接进入各企业“品牌设置”。详见 [租户演示说明](docs/tenant-demo.md)。

同一浏览器可同时登录多个企业：平台 /t/1/login、星河 /t/162/login、青禾 /t/163/login。旧企业名链接仍兼容，登录令牌和缓存按租户隔离。

- 登录、用户、角色、部门、菜单、租户、字典和审计日志。
- 客户、联系人、商机、跟进、产品管理。
- 销售订单的创建、编辑、审核，以及商机转订单；重复点击不会重复创建。
- 经营工作台：客户数、商机金额、订单金额、已审核金额、订单趋势和商机阶段，均来自数据库。
- 企业品牌管理：一键应用预设，修改名称、Logo、浏览器图标、默认头像、登录背景、主题色、版权署名和标题/图标映射；无须重新编译。
- Docker Compose：MySQL、Redis、Java API、Nginx，包含持久化与健康检查。
- 自主编写的 CRM / ERP / BPM SQL、虚构演示数据、迁移记录与校验和。
- AI 智能中心：十位原生数字专家、流式会话、四个真实向量知识库、九项文档技能、业务工具、长期记忆；支持地图/企查查/时间 MCP 与 Harness 真实研发执行，原经营报告继续可用。
- 原生 IoT：七类产品、25 个设备 / 视频通道，MQTT 上报、IoTDB 历史、控制回执、五类联动告警、设备影子与 OTA。
- 三维园区与视频：复用 GitHub 场景模块、CC0 模型和 Frigate，人员区域检测联动原生告警；烟感阈值演练明确标注为传感器规则。
- 原生 BPM / ERP：检修、差旅、采购三套审批模板，供应商、传感器入库与库存演示。
- 独立 uni-app H5：<http://localhost:8081>，客户拜访同步 PC，原生专家会话与丰富设备遥测共用后端。
- 完整 Docker 一键启动，包含内部时间 MCP；迁移、演示配置和已有数据持久化。

进入 **平台管理 → 品牌管理**，选择另一企业品牌并点击 **一键应用品牌**。已打开的页面在 15 秒内同步，刷新和容器重启后继续生效。参见 [品牌配置](docs/branding.md)。

## 工程结构

```text
app/yudao/                  后端原仓库，保留框架结构与 MIT 许可
app/yudao-ui-admin-vue3/    前端原仓库，增加品牌层和工作台
app/yudao-ui-admin-uniapp/  独立 H5 原仓库与 Work 专用入口
branding/presets/          可版本管理的品牌模板
branding/current.json      当前部署品牌（运行数据，不提交）
branding/assets/           本地品牌资源
deploy/mysql/              自主编写的业务建表、扩展与演示数据迁移
deploy/compose*.yaml        开发和完整容器编排
scripts/                   构建、初始化、启动和验收
docs/                      架构、部署、许可证、演示与验收记录
extensions/park/           复用的三维渲染模块、许可模型和设备绑定
.runtime/                  本机密码、编译日志与测试截图（不提交）
```

## 范围与限制

当前运行与边界以 [原生能力交付说明](docs/native-delivery.md) 和 [验证记录](docs/native-verification.md) 为准。已有真实知识检索与已发布审批流程。硬件、视频素材、园区布局均为演示；本版未接专用视觉烟火模型、真实工程 BIM、自动多 Agent 团队，另一个原生 AI 模块的绘图/音乐/工作流未启用。CRM 的合同/回款专用审核仍需按企业规则配置。

本次没有下载或使用受单独条款限制的官方 CRM / ERP SQL 附件。业务 SQL 根据已公开的实体、枚举和服务查询自行编写；基础 system / infra / quartz 初始化来自 MIT 仓库内 SQL。保留上游许可证。品牌替换不等于获得商标授权，更多依赖范围见 [许可证清单](docs/license-inventory.md)。

参见 [演示脚本](docs/demo-script.md)、[数据库设计](docs/database-design.md)、[验收记录](docs/verification.md) 和 [后续计划](docs/next-steps.md)。

新增 [低代码网页与智能体业务接入](docs/lowcode-and-agent-integration-20261123.md)：表单拖拽、问卷发布、匿名收集、原生条件审批，以及 MaxKB 免费版 MCP 工具示例。

扩展 [低代码场景与 AI 演示库](docs/lowcode-ai-gallery-20261124.md)：分步/联动/自动核算、办理看板、三套复杂场景，以及四个智能体和 13 项原生工具资产。

源码核查历史：[底座能力核查与复用优先方案](docs/native-capability-audit.md)。本版已按复用优先路线完成原生 AI1 / IoT 与业务配置，视频、三维仅补充底座缺口。
