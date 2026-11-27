# 架构

公开源码补充（2026-11-27）：当前源码入口见根 README。基础工程使用 `upstream-lock.json` 固定来源，`public-source-lock.json` 与 `patches/public/` 提供当前完整 Work 差异；bootstrap 优先应用完整快照。本文原始架构图记录早期模块结构，后续 AI、IoT、应用中心与数据工具扩展另见当前项目说明。

```mermaid
flowchart TB
  browser[PC / 手机浏览器] --> nginx[Nginx · localhost:8080]
  nginx --> vue[Vue 3 + Element Plus]
  nginx --> api[Spring Boot 3.5 · JDK 17]
  vue --> brand[运行时品牌 JSON 与本地图片]
  api --> system[原生 system / infra]
  api --> crm[原生 CRM]
  api --> erp[原生 ERP]
  api --> bpm[Flowable / BPM]
  api --> work[Work 品牌服务 / 经营统计 / 商机转单]
  crm --> db[(MySQL 8)]
  erp --> db
  bpm --> db
  work --> db
  system --> db
  api --> redis[(Redis 6.2)]
  work --> brand
```

保持模块化单体，无新增网关、注册中心或消息中间件。Work 扩展在 `yudao-server/.../server/work/`，通过原生认证和权限系统接入。品牌为部署级，业务为租户级；自定义统计和转单 SQL 显式加当前租户，原生模块沿用框架的租户拦截器。

CRM 与 ERP 的客户、产品实体不同，采用独立关联表衔接。转单调用原生 ERP Service，保留其价格计算与校验。界面保持上游 Vue 工程结构，通过全局品牌状态、公共组件与模板编译插件集中处理品牌。

各原仓库仍保留 Git 元数据。根目录项目保存部署、文档和品牌模板，修改上游时应记录固定 commit 和自有变更，以便今后选择性升级。

根仓库不嵌入两个上游 Git 仓库，使用 `upstream-lock.json` + `patches/*.patch` 固定源码来源和 Work 改动。当前本机 `app/` 中有完整可编译源码及各自 Git 提交；换机器时运行 `bootstrap.ps1` 重建。更新前后端提交后运行 `export-patches.py` 同步根仓库补丁。
