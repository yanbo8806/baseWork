# DeepSeek Harness 与 Superagent 来源

- dsh-superagent-prototype：MIT，Copyright (c) 2026 DeepSeek Harness Team，固定提交 6337fc823ce20251c8de8085948165c81aaa701e。
- vendor/superagent-core 保留原 src/core 文件，LICENSE 随目录提供。本项目复用其 Trigger、Policy、Ticket、Assignment 状态机。
- 代码执行使用 @deepseek-ai/dsh-sdk-client 0.2.1-rc.3 与同版本 DeepSeek Harness。通过独立 SDK 子进程运行真实模型和原生文件/命令工具。
- Work 提供认证请求入口、SQLite 持久化适配、演示仓库、确定性验收及前端。任务来自用户明确发起，不启用自主监听来源；此配置不伪造 GitHub 身份或通知。
- 当前交付为 Work 本地研发演示适配，并非原 GitHub/飞书原型的完整托管服务。GitHub PR 发布需额外仓库账号配置。
