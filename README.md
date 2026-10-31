# Work工作台

企业业务平台首版，基于芋道 JDK 17 开源底座与 Vue 3 管理后台。当前交付以可运行的客户经营和订单流程为主，后续再做演示视觉优化。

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

- 登录、用户、角色、部门、菜单、租户、字典和审计日志。
- 客户、联系人、商机、跟进、产品管理。
- 销售订单的创建、编辑、审核，以及商机转订单；重复点击不会重复创建。
- 经营工作台：客户数、商机金额、订单金额、已审核金额、订单趋势和商机阶段，均来自数据库。
- 企业品牌管理：一键应用预设，修改名称、Logo、浏览器图标、默认头像、登录背景、主题色、版权署名和标题/图标映射；无须重新编译。
- Docker Compose：MySQL、Redis、Java API、Nginx，包含持久化与健康检查。
- 自主编写的 CRM / ERP / BPM SQL、虚构演示数据、迁移记录与校验和。
- AI 智能中心：本机真实模型生成经营分析、日报与跟进建议，事实快照和建议分别展示。
- IoT：24 台虚拟设备、定时遥测、离线/流量告警、确认与恢复、设备曲线。
- 独立 uni-app H5：<http://localhost:8081>，客户拜访同步 PC，订单/商机/AI/设备共用后端。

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
.runtime/                  本机密码、编译日志与测试截图（不提交）
```

## 范围与限制

当前已跑通销售闭环、真实本地 AI、IoT 模拟和独立 H5，演示步骤见 [第二阶段演示说明](docs/phase2-demo.md)。后续继续做精细视觉优化、真实 IoT 硬件、知识库和正式企业集成；不把未接入的原版模块当作已启用功能。CRM 的合同/回款审核需另行配置流程模型。流程设计器和基础查询可用，暂未发布企业审批流程。

本次没有下载或使用受单独条款限制的官方 CRM / ERP SQL 附件。业务 SQL 根据已公开的实体、枚举和服务查询自行编写；基础 system / infra / quartz 初始化来自 MIT 仓库内 SQL。保留上游许可证。品牌替换不等于获得商标授权，更多依赖范围见 [许可证清单](docs/license-inventory.md)。

参见 [演示脚本](docs/demo-script.md)、[数据库设计](docs/database-design.md)、[验收记录](docs/verification.md) 和 [后续计划](docs/next-steps.md)。

最新源码核查与丰富功能路线：[底座能力核查与复用优先方案](docs/native-capability-audit.md)。下一版以原生 AI1 / IoT 和已有业务模块为主，视频与三维仅作补缺。
