# dsh-superagent 接入专家可行性

核查日期：2026-11-01。

后续实现：已交付真实 Harness 本地研发演示，含两个案例、代码diff、独立测试和原生会话提交；详见 [Harness 演示说明](harness-demo.md)。下文是实施前的可行性核查记录，GitHub/飞书完整监听和PR发布仍未配置。

结论：可接入，建议定位为 **研发协作专家**。在现有数字员工入口呈现一个专家，后台由独立 DeepSeek Harness 执行服务负责长期任务、仓库工作区、测试和 PR；Work 负责租户身份、授权、任务提交、进度和结果展示。

## 核查对象

- 仓库：https://github.com/deepseek-ai/dsh-superagent-prototype
- 已检出的提交：6337fc823ce20251c8de8085948165c81aaa701e，包版本 0.1.0。
- [README](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/6337fc823ce20251c8de8085948165c81aaa701e/README.md) 明确声明这是研究原型，非官方 DeepSeek 产品，并非文章中所有设计都已实现。
- [LICENSE](https://github.com/deepseek-ai/dsh-superagent-prototype/blob/6337fc823ce20251c8de8085948165c81aaa701e/LICENSE) 为 MIT，修改和分发需保留版权与许可文本。运行依赖仍需随最终交付版本核查。
- 原部署文档固定 Harness 安装版本 @deepseek-ai/dsh 0.2.1-rc.3，本次确认该包在 npm 可获取；插件引擎要求为 ^0.2.1-alpha.2。

## 它实际提供什么

| 能力 | 源码或文档证据 |
| --- | --- |
| 监听一个 GitHub 仓库的请求、讨论、PR 与 CI；可选飞书机器人 | src/sources/、README、docs/006-deployment.md |
| 判断请求是否被允许，形成授权任务 | src/core/engine.ts、evals.ts、policy.ts |
| 每个任务独立 Session 和目录，可用 git worktree 准备 | src/executor/dsh.ts、docs/003-execution.md |
| 排队、工作并发、失败恢复、暂停、重试、停止 | src/app/effects.ts、src/executor/、src/core/ |
| 交付代码修改和 PR，接收 CI / 审核后续消息 | GitHub Source、任务订阅和 worker 提示词 |
| 管理看板展示进行中、等待人工、阻塞、完成与历史 | src/client/、src/app/api.ts、docs/005-panel.md |

最适合“修复某仓库的缺陷”“实现明确功能并测试”“跟进 PR 审核 / CI”等研发工作。地图出行、企业尽调等现有专家仍通过其业务 MCP 工作；该仓库没有提供这些业务数据能力。

## 与现有 Work 的接法

1. Work 保留现有专家列表和租户登录，新增“研发协作专家”。长期任务使用独立任务记录，不能把一个长执行进程塞进一次阻塞聊天请求。
2. Work 服务端验证 tenant_id、user_id、agent_id 和目标仓库，创建带幂等键的任务；用户输入不能覆盖可信身份字段。
3. 在 DSH 侧增加 Work Source，把平台请求转换为 Trigger。使用官方 SourceRegistry / SourceContext.receive 扩展点，保留其 Policy、Ticket、Assignment 状态机。
4. 通过 Work Channel 将进度、待回答问题、测试摘要和 PR 链接回传平台；用户可追问、停止或重试。
5. 原管理接口可读取 /orchestrator/api/state、tickets、tickets/:id，及 retry / stop；**当前 API 没有通用 POST create-ticket 或 chat-completions 入口**，提交任务需要新增 Source / 适配层。
6. 原管理 API 仅允许 loopback Host 与指定请求头，不能把它直接暴露给浏览器或租户。由执行容器内适配层连接，在 Work 网关做身份验证。

建议第一版只接一个明确授权的 GitHub 仓库，交付 PR 后由人审核合并，再逐步增加监听来源。

## 部署与租户边界

- 它是 Harness bundle，依赖 DSH agents、sessions、tools、skills、webserver 等服务，不是把地址填进当前 MCP 页就能运行的独立 MCP Server，也不是一个模型权重。
- 原版要求 GitHub 专用用户账号、仓库读写权限、gh CLI，并在启动时检查账号和仓库。GitHub App 不符合其原通知监听方式。飞书为可选。
- 原版针对单仓库部署，没有本项目的 SaaS 租户授权层。建议每个租户/授权仓库独立执行服务、状态库、工作目录与凭据。不能仅为共用执行器加一个 tenant_id 字段后就宣称隔离完成。
- 官方运行说明采用 tmux / sh / git 工具链，本机 Windows 建议通过 Linux 容器或 WSL2 部署该运行时。后台执行不能挂载无关项目、宿主机凭据或 Docker 管理接口。
- 原 worker 可执行命令，工作目录和命令包装器并不构成系统隔离边界；必须把操作范围落在执行环境权限上。这是该仓库文档明确说明的运行特性。
- 可评估复用当前配置的 DeepSeek 对话接口，但 Harness 需要独立配置模型提供方并做真实兼容性验证。

## 已做的验证

本次只做源码核查和隔离的可行性探针，未在当前系统创建可执行专家、未运行 Harness、未向 GitHub 或飞书发送消息，也未修改任何业务仓库。

在本机 Node 24.19.0 下，将上游 src/core 进行 TypeScript 转译，使用原 Engine 和 MemoryRepositories 执行 10 项检查：

- 工作台消息可转换为 Trigger，重复消息去重。
- 准入产生研判候选，接受后生成 Ticket 和 Executor Assignment。
- 状态从排队进入工作；ready 且 PR 未关闭时仍等待审核。
- 接收明确的 merged 事件后才把任务记为已合并。
- Channel 回传可交由 Work 适配层发送。
- 分离的引擎/存储互不读取任务，额外的租户适配规则拒绝不匹配事件。

**探针的研判和执行器是内存测试桩。** 这些检查证明任务接口可适配，不代表已验证真实模型编码、命令执行、测试或 PR 交付；租户隔离是拟议适配方案的验证，不是原型自带的多租户能力。

证据：.runtime/research/dsh-superagent/core-probe-result.json；探针脚本 probe-core.cjs 与固定提交源码同目录。

完整接入前需要确定：目标代码仓库、专用 GitHub 账号/令牌、允许的分支和执行范围、Harness 模型配置；飞书账号按需补充。尚未配置的外部授权应显示待配置，不能伪造已创建 PR 或已执行测试。
