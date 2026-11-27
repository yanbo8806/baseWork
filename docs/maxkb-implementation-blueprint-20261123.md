**MaxKB × Work 实施设计与任务清单**

日期：2026-11-23。本文件是拟实施方案，所有新增类、接口、表和部署文件均尚未创建；名称用于估算与设计评审。项目选择、许可与商业交付结论见 [研究报告](E:/gongju/baseWork/docs/maxkb-commercialization-and-integration-20261123.md)。研究采用 MaxKB `v2.10.10-lts` / `5290738e7fe8bea2ce42d7c173e8f04604af595d`。

**一套引擎适配，支持两种交付方式。**

| 内容 | 单独部署的 AI 产品 | 融入 Work 的 AI 能力 |
| --- | --- | --- |
| MaxKB 核心与补丁 | 相同固定版本及补丁集 | 相同固定版本及补丁集 |
| 应用模板 | 相同模板格式、参数定义与兼容版本 | 相同模板，增加底座能力绑定 |
| 企业身份 | 单企业账号；选定许可下的本地管理或 SSO | Work 会话、租户和用户，经适配建立映射 |
| 业务连接 | 绑定客户已有系统或 Work 普通版 | 直接复用当前 Work 业务服务 |
| 安装 | AI 服务组合及专属数据目录 | Work 服务加 MaxKB 实例注册 |
| 运营 | 单客户容量、备份与维护 | 统一目录、租户开通、用量、实例健康与审计 |

首期一租户绑定一个独立 MaxKB 实例，实例内使用默认工作空间。实例 ID、应用 ID、租户 ID 分开保存；跨实例相同 `default` 名称没有业务含义。后续可增加企业版共享实例适配，但不能通过前端传入一个 `workspace_id` 就宣称实现隔离。

**先复用当前工程的真实扩展点。**

| 现有文件/能力 | 可复用内容 | 仍需新增 |
| --- | --- | --- |
| [Ai1SessionToolProvider.java](E:/gongju/baseWork/app/yudao/yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/harness/session/Ai1SessionToolProvider.java) | 从持久会话取得租户与用户，给专家增加工具 | MaxKB 子任务调用实现、权限复核和调用深度限制 |
| [Ai1McpClientTool.java](E:/gongju/baseWork/app/yudao/yudao-module-ai1-springai/src/main/java/cn/iocoder/yudao/module/ai1/harness/mcp/Ai1McpClientTool.java) | Streamable HTTP、请求头、MCP 工具客户端 | 两端协议联调；动态用户上下文不等于已有静态 Header 配置 |
| [WorkMcpSecrets.java](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkMcpSecrets.java) | 按租户保存和加密凭据的实现模式 | MaxKB 实例/应用凭据引用、轮换与恢复流程 |
| [WorkAgentTools.java](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkAgentTools.java) | 已有客户统计、设备状态等受控查询 | 稳定的 HTTP/MCP 服务接口及参数、返回 Schema |
| [WorkModuleWebConfiguration.java](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/WorkModuleWebConfiguration.java) | 后端模块套餐拦截 | 新路径登记；异步执行时重新建立身份与检查权限 |
| [PipeAssistantService.java](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/pipe/PipeAssistantService.java) | 现有预览、确认、取消与用户归属校验 | 可复用的草稿动作接口、输入摘要与幂等结果 |
| [AiWorkflowServiceImpl.java](E:/gongju/baseWork/app/yudao/yudao-module-ai/src/main/java/cn/iocoder/yudao/module/ai/service/workflow/AiWorkflowServiceImpl.java) | 已有 TinyFlow 保存和运行 | 目录关联、保留现有流程；不做跨引擎 JSON 自动转换 |
| [modules.json](E:/gongju/baseWork/deploy/modules.json) | 模块、API 前缀、依赖与套餐目录 | 拟新增 `ai-studio` 能力，业务模板声明各自依赖 |
| [manage-standalone.py](E:/gongju/baseWork/scripts/manage-standalone.py) | 客户实例、版本和数据分离 | AI 服务组合、PostgreSQL 和文件备份、健康检查与升级验收 |

这些是复用候选，不意味着已有 Java `@Tool` 类已经对外提供 MCP 服务。新增连接层应调用经过权限验证的业务 Service；不能为了接入而将现有内部方法全部开放。

建议 Work 后端新增 `server/work/aistudio/` 包，先仍放在现有模块化单体中：

```text
WorkAiApplicationController   应用目录、用户授权、发布版本、运行入口
WorkAiExecutionService       运行状态、用户归属、幂等、超时和预算
AiApplicationEngine          统一调用契约；初期只要求 MaxKB 适配落地
MaxKbEngineAdapter          上游认证、会话创建、SSE/错误/引用归一化
WorkAiConnectorService      工具 Schema 与业务 Service 连接
WorkAiIdentityBridge        实例/身份映射及短期受限调用上下文
WorkAiEventDispatcher       事件去重、异步任务、BPM 关联
```

前端拟放入 `src/views/ai-studio/`：应用目录、模板安装向导、运行记录和服务设置。高级画布继续复用 MaxKB 独立管理前端，通过鉴权后的专属入口进入；同为 Vue 3 不代表组件和状态可直接混编。普通使用者先用 Work 原生运行界面，管理员设计器的单点登录单列任务。试点可以保留管理员二次登录并明确标记；正式版若承诺统一登录，则验收必须覆盖管理端登录和撤权。

在选定的许可路线下，MaxKB 侧仅维护必要补丁：品牌配置加载、可信身份桥、受控连接器上下文注入、必要的管理自动化接口。保留上游 `application/flow` 调度、RAG 与模型适配。不要通过修改商业许可验证来解锁 X-Pack；所需能力采用合法采购或独立实现。

**统一目录与调用契约。**

拟新增的表应使用新的、尚未占用的迁移序号，全部按本项目迁移政策登记。本轮不预占现有迁移编号。

| 拟新增表 | 最小字段/唯一性 | 用途 |
| --- | --- | --- |
| `work_ai_engine_instance` | `id, tenant_id, engine, base_url, credential_ref, engine_version, status` | 每租户允许使用的引擎实例，地址由有权管理员配置 |
| `work_ai_application` | `tenant_id, id, engine_instance_id, remote_application_id, active_release_id, capabilities` | 稳定目录 ID 与远端应用关系 |
| `work_ai_application_release` | `application_id, version, remote_version, config_hash, required_modules, required_tools` | 不可变发布记录与依赖 |
| `work_ai_session_link` | `tenant_id, user_id, application_id, local_session_id, remote_chat_id, remote_identity_ref` | 校验会话归属，避免让客户端指定远端 chat ID |
| `work_ai_execution` | `tenant_id, user_id/service_principal, app_release_id, run_id, idempotency_key, status, trace_id` | 幂等运行、审计和状态机；租户+调用主体+应用+幂等键唯一 |
| `work_ai_connector_binding` | `tenant_id, connector_code, credential_ref, scope, version` | 配置与密钥解耦，连接器权限可复查 |
| `work_ai_event_outbox` | `tenant_id, event_id, event_type, resource_id, payload_version, status` | 事务后事件处理、去重和恢复 |

已有凭据和日志基础设施能承载的部分优先复用，最终 DDL 在接口验证后精简。应用快照、运行输入、日志分别设保留期；原业务事实仍以原表为准。

以下 URL 均是拟议的 Work API：

| 接口 | 行为 | 授权边界 |
| --- | --- | --- |
| `GET /admin-api/work/ai-studio/applications` | 当前用户可使用的应用 | 套餐 + 应用授权 + 状态 |
| `POST /admin-api/work/ai-studio/applications/{id}/runs` | 提交输入并返回 `runId`，可选受支持的流式响应 | 发布版本 + 输入校验 + 预算 + 幂等 |
| `GET /admin-api/work/ai-studio/runs/{id}` | 查询状态、结果及允许展示的引用 | 当前租户及创建用户；管理审计需独立权限 |
| `GET /admin-api/work/ai-studio/runs/{id}/events` | 以鉴权请求读取 SSE，按事件编号恢复 | 不通过 URL 查询参数传长期令牌 |
| `POST /admin-api/work/ai-studio/actions/{id}/confirm` | 用户确认具体业务草稿 | 草稿归属、版本、时效、输入摘要及当前业务权限 |
| `POST /admin-api/work/ai-studio/actions/{id}/cancel` | 取消待确认动作 | 状态校验与创建用户归属 |

客户端只提交业务输入和本地会话标识；不接受客户端指定 `tenant_id`、执行 `user_id`、引擎地址、管理 Key 或审批结果。浏览器持有的是 Work 登录会话，MaxKB 凭据只在后端使用。输入资源 ID 也必须经过行级授权。

统一返回建议包含 `runId, status, answer, citations, usage, actions, traceId`。`citations` 保存原文件 ID、页/段与访问方式；`usage` 在上游没有报告时标记未知，不能编造用量。SSE 先定义 `started / delta / citation / action_required / usage / completed / failed`，对断连恢复、上游错误及部分输出保留明确语义。复杂 MaxKB 表单节点、思考过程和多模态附件先单列能力位，不宣称 OpenAI 兼容接口能够保真传递全部内容。

上游固定版本可核实的运行接口是：

```text
POST /chat/api/open
POST /chat/api/chat_message/{chat_id}
POST /chat/api/{application_id}/chat/completions
POST /chat/api/mcp
```

路径由 MaxKB 的管理/对话前缀配置影响；初期固定默认前缀并在适配器配置中声明。应用管理接口处于 `/admin/api/workspace/{workspace_id}/application...`。社区版管理接口以登录态服务管理页面，不能把它和商业系统 API Key 认证混为一谈。最初少量试点应用可人工创建和绑定；自动化开通时明确选择自有窄管理接口或购买的系统 API。

**身份、知识权限与双向工具调用。**

调用权限取交集：Work 当前用户可访问范围 ∩ 已发布应用允许范围 ∩ 连接器允许范围 ∩ 当前业务服务校验结果。模型产生的参数只能选择业务对象，不能扩大这个交集。

```mermaid
sequenceDiagram
  participant U as 员工
  participant W as Work 入口
  participant A as AI 适配层
  participant M as MaxKB
  participant C as 受控连接器
  participant S as 原业务服务
  U->>W: 选择应用并提交业务输入
  W->>A: 已认证会话
  A->>A: 校验租户、员工、应用、预算及发布版本
  A->>M: 应用输入与受保护的运行上下文
  M->>C: 工具参数 + 受限服务调用凭据
  C->>C: 验证签名/受众/有效期，重新检查授权
  C->>S: 按员工范围查询或创建草稿
  S-->>U: 可查看的结果 / 待确认草稿
  U->>W: 确认具体草稿
  W->>S: 再次验权、检查版本并幂等提交
```

“受保护的运行上下文”是需要实现的服务端通道，不能直接把签名令牌塞进提示词、公开 `form_data`、画布默认参数或模型可编辑的工具参数。为每次运行建立短期凭据/不可猜测的句柄，绑定实例、应用发布版本、租户、用户、允许工具、执行 ID、有效期和预算；节点执行器或内部代理注入 Header。节点记录和导出模板不得包含凭据。底座调用上下文在 Java 服务重新验证，不能只信任引擎传来的明文用户 ID。

为方便首期验证，可由 Work 在调用前进行已授权的数据查询，将最小数据快照作为业务输入交给 MaxKB，此时不开放 MaxKB 回调写接口。这样可以独立验证应用体验；动态工具与真正的双向调用必须等上下文桥完成后验收。

社区版共享应用 Key 方案有两层限制：Work 必须按用户保存并校验本地到远端会话的映射；MaxKB 员工级长期记忆先关闭，避免 Key 级身份被当成员工。禁用记忆不等于已完成知识权限隔离。对所有员工共同可见的资料可按应用共享；不同权限资料通过 Work 受控检索，或在选定版本/适配实现中做检索前过滤。员工级历史、文件、会话及长期记忆启用前，需要独立身份映射验收。

AI1 调用 MaxKB 时，优先经 `Ai1SessionToolProvider` 添加一个限定应用的子任务工具，由 Work 适配器维护上下文和超时。原生 MaxKB MCP 可用于一次性问答验证，但当前实现每次新建匿名会话，并在内部汇总流式答案。连续会话、表单中断、文件传递和流式展示应采用已验证的专用接口适配，或另做明确的 MCP 扩展。

MaxKB 调用 Work 时，首批连接器建议如下：

| 工具标识（拟） | 用途 | 第一阶段行为 |
| --- | --- | --- |
| `work.customer.search` | 按员工范围查客户 | 只读、分页、限定字段 |
| `work.sales.summary` | 获取可见客户/订单统计 | 复用现有查询权限与金额口径 |
| `work.inventory.available` | 查询指定商品可用库存 | 原 ERP 服务只读接口，明确仓库和时间 |
| `work.ocr.result` | 获取本人 OCR 结果 | 只允许已授权、已完成的任务 |
| `work.knowledge.search` | 按员工权限检索原知识 | 返回内容、来源、版本和权限范围 |
| `work.customer.followup.draft` | 生成客户跟进草稿 | 不直接创建正式跟进记录 |
| `work.quality.disposal.draft` | 生成质检异常处置草稿 | 人工确认/既有审批后进入正式状态 |
| `work.device.alarm.read` | 读取可见设备告警 | 只读；设备控制单列业务授权与验收 |

每个连接器提供中文说明、JSON Schema、输入限制、权限要求、返回样例、是否写入、超时和错误分类。业务使用者只配置业务字段；连接器作者可以开发代码，但发布到客户前需校验出站地址、依赖、日志和权限。不要把任意 SQL 或全库账号作为通用节点提供给业务人员。

写入采用“草稿 → 确认/审批 → 原业务 Service 提交”。草稿保存输入摘要、资源版本和有效期。用户修改草稿后重新校验和确认；确认重试返回同一结果，不能重复建单。网络超时后的写请求先查幂等状态，不能盲目重发。审批期间权限改变时，在执行时重新检查。

**知识与模型尽量统一使用入口，保留明确的数据归属。**

AI1 的 Milvus 与 MaxKB 的 pgvector 不直接共享表或向量。即使使用同一向量模型，分段、元数据、索引与权限结构也可能不同。首期每类资料选择一种方式：

- 已有受限业务资料：Work 提供按当前用户过滤的检索接口，MaxKB 消费检索结果。
- 专门给 MaxKB 应用使用的资料：在 MaxKB 建索引，Work 保存来源 ID、版本、校验和和许可范围；同步删除、撤权及失效标记。
- 同时服务两个引擎的资料：原文以一个系统为权威来源，两个索引独立重建，避免双向人工编辑。撤权/删除事件优先于异步索引更新，在检索和下载处立即阻断。

模型凭据不在两个前端反复填写。可以由 Work 统一保存配置并按租户分发最小可用凭据，后续再建设模型代理。已有 MCP 密钥管理可以参考，但不能把它直接等同于已经存在覆盖全部模型协议的网关。聊天、Embedding、Rerank、OCR、语音分别验证；OpenAI 兼容聊天并不保证它们兼容。

记录引擎返回的 Token 用量及模型版本，再由价格快照估算成本；未返回的指标显示“未提供”。租户设置月预算、运行时限、并发和单次调用上限。以一个调用链 ID 关联 AI1、MaxKB、工具、原业务操作，避免只在模型回复中声称“已完成”。

**事件和长流程交给可恢复的业务任务。**

以“质检异常 → 资料分析 → 处置审批”为例：业务事务提交后写入 outbox；任务按 `(tenant_id,event_id,application_release)` 去重，读取授权数据，调用 MaxKB 生成建议，创建业务草稿，再关联 BPM 流程。审批结果由签名/鉴权后的回调进入任务状态机，不接受模型输出的 `approved=true`。

后台任务使用显式、权限有限的服务主体，或执行时仍有效的用户委托；不依赖浏览器登录线程，也不默认使用平台管理员。重复回调只推进一次状态，失败保留真实状态和可重试原因。审批可能等待数天时，结束本轮模型调用，持久化阶段结果，后续再启动新阶段。

建议首期状态包括 `QUEUED, RUNNING, WAITING_CONFIRMATION, WAITING_APPROVAL, SUCCEEDED, FAILED, CANCELLED`；重启恢复检查外部动作是否已完成，再决定是否重试。事件、业务状态及 AI 文本相互分离，模型不能直接修改执行状态。

**发布包、客户实例和升级流程。**

MaxKB 当前官方构建将 Python、PostgreSQL、pgvector、Redis 和服务启动脚本装入镜像；独立部署不能简单描述为一个无状态 Web 服务。源码配置支持外部数据库/缓存，但拆分部署的健康检查、迁移和故障恢复仍需我们验证。

拟增加 `deploy/maxkb/`、MaxKB 服务清单及对应安装器扩展，先用官方结构完成固定版本验证。正式包保存引擎 commit、补丁、镜像 digest、依赖清单、许可证、对应源码及适用构建材料；开发解析后的依赖应锁定，不能仅凭源码 tag 就认为容器及全部依赖也可重现。官方基础镜像的 Redis 等依赖版本与 Work 当前版本不同，需按实际镜像核验许可，不能沿用 Work 的 Redis 6.2 结论。

```text
release/
  manifest.json            公共程序版本、兼容矩阵、镜像摘要
  compose.yaml             服务与持久化定义
  templates/               去除客户凭据的模板与资源依赖
  sources-and-notices/     对应源码/提供方式、许可和变更说明
  manage.py                安装、状态、备份、恢复与升级
customer-instance/
  installation.json       本企业身份、模块、版本与实例映射
  private-config/         独立密钥和连接配置
  branding/               企业素材
  data/                   数据卷挂载配置或独立存储位置
  backups/                备份清单与加密材料引用
```

发行包不带本机数据库、客户文件、已有 API Key 或通用管理员密码。初次安装生成随机凭据；对外访问配置 HTTPS，管理接口仅经认证入口可达。当前 Work 已占用默认 8080；本地试点选择检查后可用的独立端口，最终通过明确路由或独立域名接入，不改动现有运行入口。

品牌、业务数据和密钥属于客户实例。备份涵盖 PostgreSQL、文件/配置、模板映射、凭据恢复所需材料及 Work 关联状态，且需一致性方案。官方目录拷贝恢复说明限同版本迁移且要求停止服务；不能对运行中的数据库目录随意复制并称为可靠备份。

升级步骤：冻结发布配置 → 备份并在隔离环境试恢复 → 验证目标版本迁移 → 先升级一个试点实例 → 检查关键应用/权限 → 再批量推进。数据库升级后不能只换旧镜像宣称回滚完成；回退需兼容检查或恢复备份。全新安装、连续升级和失败恢复分别验收。

**阶段任务与完成标准。**

| 任务 | 产出 | 通过标准 |
| --- | --- | --- |
| M0：基线与独立环境 | 固定版本、镜像摘要、可运行实例、部署证据 | 启动/重启后用户、知识、应用和文件保留 |
| M1：一个知识应用 | 制度/产品文档样板、模型绑定和应用发布 | 真实回答、可访问引用、未知问题处理、错误可见 |
| M2：入口适配 | Work 应用卡片、后端代理、运行与会话记录 | 原身份登录后可调用；API Key 不到浏览器；错误和流式输出正确 |
| M3：身份与隔离 | 双租户、双员工、资料权限与会话映射 | 修改 ID、撤权、缓存、历史、文件及记忆测试均符合权限设计 |
| M4：双向连接 | AI1 调 MaxKB；MaxKB 调 2–3 个 Work 查询工具 | 每次执行有真实返回及关联日志；上下文无法被业务输入覆盖 |
| M5：一条业务写入链 | 客户跟进或质检处置草稿 | 预览/修改/确认可用；重复请求只产生一条正式业务结果 |
| M6：独立交付包 | 品牌、模板、安装升级、许可证/源码材料 | 在干净实例安装，恢复和升级后客户配置/数据正确 |
| M7：用户配置验证 | 模板向导与说明 | 业务使用者按说明完成资料绑定、测试和发布，记录实际耗时与卡点 |

优先级为 M0–M3 验证可行性；M4–M6 形成产品闭环；M7 决定是否真的降低使用门槛。研究报告中的工时是这些边界下的初步估算。

正式验收至少覆盖以下案例，当前均为待执行：

| 类别 | 必测案例 | 结果判定 |
| --- | --- | --- |
| 租户隔离 | A 租户引用 B 的应用、文件、知识和运行 ID | 服务端拒绝，日志不泄露 B 的内容 |
| 员工隔离 | 同租户不同员工交换会话 ID；共享 Key 记忆策略 | 无越权历史/记忆；权限策略与设计一致 |
| 权限变化 | 运行中撤销业务权限，资料同步尚未完成时撤权 | 下一次读取/提交立即按现权限拒绝，缓存不绕过权限 |
| 身份通道 | 业务输入修改租户、用户、批准状态和调用 Header | 不改变可信身份，拒绝无效/过期凭据 |
| 业务写入 | 重复确认、超时重试、审批重复回调 | 一个业务动作只提交一次，能查询最终真实状态 |
| SSE 与超时 | 断流、取消、慢模型、MCP 无响应 | 明确状态；不显示虚构完成；资源有界释放 |
| 知识质量 | 代表性问答、无答案、冲突资料、扫描 PDF | 可追溯引用与错误归因；阈值由样本集和业务要求确认 |
| 工具使用 | 文档诱导模型越权调用；节点访问非允许地址 | 权限和网络边界阻断，不依靠提示词拒绝 |
| 模板可移植性 | 导出到空白客户实例 | 指出缺少资源，重新绑定；扫描无客户凭据 |
| 长任务恢复 | Celery/Work 任务中途重启；事件重复投递 | 状态可恢复、任务有去重、已完成写操作不重复 |
| 交付与升级 | 新装、同版本恢复、一次升级失败 | 数据/密钥/品牌保留，备份实际可恢复 |
| 成本与性能 | 真实模型下并发梯度与较大文档 | 报告延迟、吞吐、失败率和资源峰值，不把安装规格当 SLA |

M0–M3 后评审是否进入完整开发：如果知识与编排体验明显改善、连接接口成立、权限实现可控，则推进。若需要的商业能力采购成本高于预期，或收益不足，则把已经设计的统一目录与受控连接器复用到现有 AI1/TinyFlow。

商业合同评审还需明确：GPL 交付范围；专有许可是否允许 OEM/修改/客户再分发；多实例与多客户计费；脱网授权；品牌告知；升级和源码支持；终止合作后客户实例的使用权。以上为交付清单，不代表已询价、已取得授权或已向供应商发送消息。
