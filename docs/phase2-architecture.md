# 第二阶段架构与边界

```mermaid
flowchart TB
 PC[PC 浏览器 :8080] --> WEB[Nginx Web]
 Phone[手机 H5 :8081] --> H5[独立 Nginx + uni-app]
 WEB --> API[现有 Spring Boot API]
 H5 --> API
 WEB --> Brand[运行时品牌 JSON / Logo]
 H5 --> Brand
 API --> Auth[原生登录 / 角色 / 租户]
 API --> CRM[原生客户 / 商机 / 跟进 / 订单]
 API --> AI[Work AI 队列 / 授权快照]
 API --> IOT[Work 虚拟设备模拟器]
 AI --> LLM[llama.cpp + Qwen3 4B 本地模型]
 CRM --> DB[(MySQL)]
 AI --> DB
 IOT --> DB
```

AI 模型通过统一后端适配器调用。当前用本地 Chat Completions 协议，适配器也支持 Ollama；企业需要更强模型时可改后端环境配置。模型输入不包含客户联系方式、数据库凭证或 API Key。报告仅归当前创建用户，事实段由系统生成，建议段明确待核实。没有执行模型 SQL、没有模型触发写业务操作。

IoT 模拟设备独立放在 `work_sim_*` 表，避免和未来真实设备数据混用。模拟器在后端运行，浏览器只查询，关闭浏览器后仍会更新。状态切换和告警更新放在事务内，未恢复的同设备同类型告警受唯一约束保护，避免每个 tick 重复报警。设备数量有查询上限，遥测定期清除超过 24 小时的模拟记录。

H5 使用已固定的配套 uni-app 源码工程，新入口 `work-src/` 与专用构建配置。它使用独立服务、响应式手机组件、原生客户查询/跟进接口的 Work 适配层。H5 写拜访由后端校验客户负责人范围，调用 CRM 原 Service，更新跟进与客户联系时间，并以请求 key 去重。

## 新增接口

| 前缀 | 能力 | 权限 |
| --- | --- | --- |
| /admin-api/work/ai/status | 模型可用性 | work:ai:query |
| /admin-api/work/ai/reports | 创建、列表、详情 | work:ai:query / generate，详情限本人 |
| /admin-api/work/iot/summary / devices | 设备状态与遥测 | work:iot:query |
| /admin-api/work/iot/devices/{id}/scenario | 离线、流量、恢复、自动 | work:iot:simulate |
| /admin-api/work/iot/simulation | 暂停/继续模拟 | work:iot:simulate |
| /admin-api/work/iot/alarms/{id}/acknowledge | 告警确认 | work:iot:acknowledge |
| /admin-api/work/mobile/customers | 本人客户搜索、详情 | work:mobile:query |
| /admin-api/work/mobile/visits | 拜访写入 CRM | work:mobile:visit + 客户数据权限 |
| /admin-api/work/mobile/orders / opportunities | 订单、商机查询 | work:mobile:query，管理员全部/普通用户本人 |

所有自有业务 SQL 显式过滤认证租户。任务队列只捕获授权后的数据快照，异步线程不依赖客户端传入租户。

## 交付限制

- 模型是 4B 本地模型，建议质量与大型在线模型有差距；数值事实以系统快照为准。当前报告为异步完整生成，非逐 Token 流式显示。
- 模拟 IoT 未连接 MQTT 或真实硬件，专业网关/时序存储后续接入。
- 独立 H5 已完成，不等于 APK / 小程序打包发布；对外访问仍需 HTTPS 和正式部署策略。
- 演示角色可以操作模拟设备，这一授权只用于虚构设备，不能平移到生产硬件。
