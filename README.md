# baseWork · Work 企业工作台

基于芋道开源生态扩展的企业工作台，把 **业务应用、AI 助手、表单审批、数据分析、物联网和可视化大屏** 接在同一套企业账号、租户与权限体系下。支持平台多租户模式，以及面向单个企业的独立部署方案。

本项目是对现有开源项目的集成与业务扩展。底层管理平台、AI 编排、数据库工具和 BI 引擎分别来自下列上游；Work 主要负责统一入口、身份与授权适配、业务闭环、部署编排和行业演示。

[上游项目及用途](docs/upstream-projects.md) · [部署说明](docs/deployment.md) · [第三方声明](third-party/README.md) · [完整许可证清单](docs/license-inventory.md)

## 有哪些功能

| 方向 | 仓库包含的能力 |
| --- | --- |
| 企业基础平台 | 用户、角色、部门、菜单、租户套餐、审计日志，企业名称/Logo/主题配置，多企业登录会话隔离 |
| 企业业务 | CRM 客户、商机、跟进，ERP 订单、采购与库存，BPM 审批；另有管材制造生产、质量、计件、培训等行业扩展 |
| 应用中心 | 业务/表单/AI 应用的设计、发布、员工分发；使用、设计、数据管理和发布权限分别控制 |
| 低代码与办理 | AMIS 可视化业务页面，表单、问卷、附件、条件规则、草稿与发布版本，统一申请、待办与办理记录 |
| AI 与知识库 | 原生 AI1 对话、RAG、数字专家、文档技能、受控业务工具；MaxKB 可视化编排与统一登录适配；DeepSeek Harness 研发场景 |
| 数据与报告 | CloudBeaver 数据库工具、Superset 图表/仪表盘，授权数据来源、业务核对、调研与 Word/Excel/PDF 报告导出 |
| IoT 与视频 | MQTT 模拟设备、IoTDB 历史数据、设备影子/OTA/告警，Frigate 与 go2rtc 视频联动，Three.js 园区 |
| 报表与大屏 | GoView 设计入口，独立数据的大屏实例，以及通信、消防、地质、数字政府等演示扩展 |
| 移动与商城 | uni-app 企业移动端、独立消费者商城 H5、购物车/订单与后台同步；演示流程不接真实付款 |
| OCR 与语音 | Xiaomi-OCR-0 图片/PDF 资料整理、表格与字段提取；Vosk 本地中文语音跟进扩展 |

各模块的演示数据、外部服务配置和启动要求不同，不能把“包含源码”理解为所有功能已默认部署或均已完成生产验收。

## 用了哪些开源项目

| 上游项目 | 在 Work 中负责什么 | 来源与许可记录 |
| --- | --- | --- |
| [ruoyi-vue-pro](https://github.com/YunaiV/ruoyi-vue-pro) | JDK 17 后端、租户/权限、CRM/ERP/BPM、AI1/IoT 等模块基础 | MIT；锁定 master-jdk17 的具体提交 |
| [yudao-ui-admin-vue3](https://github.com/yudaocode/yudao-ui-admin-vue3) | Vue 3 管理后台；扩展 Work 业务页面与工作台 | MIT；锁定提交 |
| [yudao-ui-admin-uniapp](https://github.com/yudaocode/yudao-ui-admin-uniapp) | 企业移动端与 Work H5 专用入口 | MIT；锁定提交 |
| [yudao-ui-go-view](https://github.com/yudaocode/yudao-ui-go-view) | GoView 可视化大屏设计器 | MIT；锁定提交 |
| [yudao-mall-uniapp](https://github.com/yudaocode/yudao-mall-uniapp) | 消费者商城 H5 | MIT；锁定提交 |
| [MaxKB](https://github.com/1Panel-dev/MaxKB) | AI 应用、工作流、知识库；Work 提供品牌、SSO 和受控业务连接扩展 | GPLv3；保留上游商业扩展边界与许可检查 |
| [AMIS](https://github.com/baidu/amis) | 业务页面渲染和可视化搭建 | AMIS Apache-2.0；编辑器包按各自声明 |
| [CloudBeaver CE](https://github.com/dbeaver/cloudbeaver) | 浏览器数据库管理与 SQL 工具 | Apache-2.0 |
| [Apache Superset](https://github.com/apache/superset) | 图表、数据集与 BI 仪表盘 | Apache-2.0 |
| [DeepSeek Harness / Superagent](https://github.com/deepseek-ai/dsh-superagent-prototype) | 研发协作执行、任务过程与本地补丁演示 | MIT；SDK 与复用核心分别记录来源 |
| [Xiaomi-OCR-0](https://github.com/xiaomi-research/Xiaomi-OCR-0) | OCR/资料提取任务实现 | 代码 Apache-2.0；权重与转换来源单独记录 |
| [Vosk](https://github.com/alphacep/vosk-api) | 本地语音识别 | Apache-2.0；模型按独立来源说明 |
| Milvus、Apache IoTDB、Frigate、go2rtc、Three.js | 向量检索、时序数据、视频与三维渲染 | 各自许可证，见详细清单 |

另使用 Spring Boot、Flowable、Vue、Element Plus、Vite、ECharts、MySQL、Redis、Nginx 等基础组件。完整版本、固定提交、素材来源和修改位置见 [上游项目及用途](docs/upstream-projects.md)。不将所有依赖或整个集成项目统一宣称为 MIT。

## Work 自己增加了什么

- 统一企业品牌、租户入口、会话隔离、菜单与模块启用管理。
- CRM/ERP 衔接、经营统计、业务扩展、自行编写的业务建表及版本化迁移。
- 业务应用与员工应用中心，围绕同一业务连接资料、规则核对、AI、审批、分析和报告。
- MaxKB、CloudBeaver、Superset 的入口、身份与角色适配，以及按用户授权读取业务数据的桥接代码。
- 独立大屏的数据模型、实例、成员授权和行业演示；管材制造业务与语音/OCR 辅助场景。
- Docker Compose、构建/启动/迁移/打包脚本，以及 API、浏览器、隔离边界和恢复检查脚本。

## 获取源码与启动

公开仓库采用 **固定上游提交 + 完整 Work 源码差异补丁** 保存方式，不把多个上游的 Git 历史重复塞进一个仓库。`app/` 由引导脚本还原；`extensions/`、`deploy/`、`scripts/` 和业务 SQL 直接随仓库提供。

### 环境

Windows PowerShell、Git、Python 3、Docker Desktop / Docker Compose、JDK 17、Maven 3.8+、Node.js 20.19+ 与 pnpm 10。不同前端子工程的具体依赖以各自锁文件为准。本机历史验证版本记录在 [部署说明](docs/deployment.md)，不代表这些组件的最新版本。

```powershell
git clone https://github.com/yanbo8806/baseWork.git
cd baseWork

# 按固定提交获取五个上游工程，校验并应用完整 Work 补丁
powershell -ExecutionPolicy Bypass -File scripts/bootstrap.ps1

# 安装演示初始化脚本的 Python 依赖
python -m pip install -r scripts/requirements-demo.txt

# 构建并启动；首次需要下载依赖、镜像和配置对应的模型资源
powershell -ExecutionPolicy Bypass -File scripts/start.ps1 -Build
```

主平台默认入口为 `http://localhost:8080`，移动 H5 为 `http://localhost:8081`。启动脚本生成本机配置和随机演示密码；账号凭据见本机 `.runtime/demo-accounts.json`。停止使用 `stop.cmd` 或 `scripts/stop.ps1`。

AI 编排/数据分析一体机并非基础启动后全部自动初始化，另外参考 [一体机首期](docs/appliance-phase1-delivery-20261125.md)、[统一工作台](docs/unified-workspace-20261126.md) 和 [独立部署](docs/standalone-edition.md)。各工具和模型会增加内存、磁盘及下载需求。

### 源码如何还原

- `upstream-lock.json`：五个基础仓库的 URL 与固定提交。
- `public-source-lock.json`：公开快照的完整补丁、SHA-256 和还原后的 Git tree。
- `patches/public/`：覆盖当前已纳入版本控制的 Work 修改及新增源码；bootstrap 优先采用这一组。
- `patches/` 其他补丁：各阶段历史交付记录；使用完整快照时不重复叠加。
- `python scripts/export-public-sources.py`：开发者更新源码后重新导出，并在临时 Git index 中校验还原结果；不重置本机应用源码。

## 目录

```text
app/                       bootstrap 还原的五个上游工程及 OCR 源码（不直接提交）
branding/                  默认品牌模板、演示 Logo 和原创示意插画
deploy/                    Compose、网关、服务配置、业务迁移和初始化数据
extensions/                AI 桥接、AMIS 搭建器、OCR、语音、园区和大屏资源
patches/public/            当前完整 Work 源码差异
scripts/                   初始化、源码导出、构建、启动、打包和验证脚本
skills/                    随项目提供的开发工作流资料
third-party/               第三方说明与五个基础上游的原始许可证
docs/                      部署、来源、业务演示与历史验证记录
.runtime/                  本机密码、模型、数据库备份、日志和截图（不提交）
deliverables/              本机离线包、镜像归档、视频和交付物（不提交）
```

## 使用边界与第三方声明

- 仓库包含研发/演示和行业示例，不提供公共在线演示服务。文档中的 localhost 或历史环境地址不是公共账号入口。
- 不上传 API Key、部署密码、实际账号文件、数据库备份、运行日志、模型权重或本机交付包。外部模型、地图、企查查和企业微信等需自行配置。
- 原 `extensions/tourism-dashboard/` 含授权尚未确认的地图/图像，**不在公开仓库中分发**。完整工程保留本地；公开构建跳过该可选页面。其他独立大屏源码仍提供。
- 保留上游 LICENSE、NOTICE、素材署名和模型来源；不使用官方另行限制的 CRM/ERP 配套 SQL 附件，业务 SQL 在本项目中自行维护。
- MaxKB 扩展沿用其 GPLv3 组件边界，不修改 X-Pack 检查；本仓库未另行指定覆盖全部原创代码的统一开源许可证。公开可读不等于对第三方代码、素材和商标重新授权。
- 历史验收记录只说明相应日期、硬件和演示配置的结果，不承诺全部模块生产可用或持续并发 AI 推理容量。上线前需完成企业自己的配置与验收。

项目说明以当前 README 与公开源码锁定文件为准；早期逐次演示说明保存在 [本机演示历史](docs/local-demo-history.md)。
