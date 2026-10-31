# 许可证与来源清单

截至 2026-10-31，对本次实际使用的来源作如下记录，不把主仓库 MIT 自动等同于全部附件、依赖或商标均无限制。

| 项目 / 组件 | 已核验信息 | 当前用途 |
| --- | --- | --- |
| ruoyi-vue-pro master-jdk17 | 克隆 commit da0d2a6... 内 LICENSE 为 MIT | Java 框架、system/infra、CRM/ERP/BPM 源码；保留 LICENSE |
| yudao-ui-admin-vue3 master | commit f6d3a83... 内 LICENSE 为 MIT | 管理后台源码；保留 LICENSE |
| CRM / ERP 配套 SQL 附件 | 官方页面写明另有使用条款 | **未下载、未使用**；按用户最新指示自主编写 SQL |
| 本项目业务 SQL / 演示数据 | 依据公开 MIT 实体及业务行为自行编写 | deploy/mysql 与生成脚本，保留来源说明 |
| MySQL 8.0.46 | Community Server GPL | 独立数据库容器 |
| Redis 6.2.24 | 所选 6.2 系列 BSD 3-Clause | 独立缓存容器，未切换较新许可系列 |
| Eclipse Temurin 17 | OpenJDK GPLv2 + Classpath Exception | JRE 镜像 |
| Nginx | BSD 2-Clause | Web 服务器与反向代理 |
| Spring / Flowable | Apache 2.0 | 后端与流程引擎 |
| Vue / Element Plus / Vite | MIT | 前端框架和工具链 |
| Apache ECharts | Apache 2.0 | 经营统计图表 |
| dhtmlx-gantt 9.1.4 | 本机 package.json 为 GPL-2.0 | 原前端包含，当前 Work 构建排除 MES 页面及其入口；打包产物检查无该库。源仓库和 lockfile 仍保留它，若交付原仓库全量依赖或未来启用 MES，必须处理该依赖许可 |
| Iconify 图标集 | 各图标集有独立许可 | ep、mdi、ant-design、carbon、radix、fa-solid、lucide 随前端本地打包，保留图标数据中的 info/license 与 notices |

没有引入 Dify、FastGPT、ThingsBoard 或 Superset。原计划关于 Superset AGPL 的表述不作为当前依赖判断，本项目未部署它。

依赖清单可通过 `pnpm licenses list --json` 导出，当前快照为 `frontend-dependency-licenses.json`。企业对外授权前仍需按最终交付形式审阅完整依赖清单、图片/图标许可及商标权；本项目不伪造已经完成法律审查的结论。

## 第二阶段新增

- yudao-ui-admin-uniapp：固定提交 1375a027081d1af649c8a3bf322cce02fded1e60，MIT，保留原 LICENSE。
- llama.cpp server：MIT，镜像摘要见 model-lock.json。
- Qwen3-4B-Instruct-2507 Q4_K_M：模型页面声明 Apache 2.0；文件 SHA-256 和来源已锁定。
- H5 图标：随工程内置 Element Plus 图标数据，其 info/license 保留。
- 没有下载官方受限 AI/IoT SQL；新增表均为本项目自主编写，未引入第三方 IoT 平台。
- 配套移动工程的全依赖许可快照见 `mobile-dependency-licenses.json`；本次 H5 仅构建 Work 专用入口，未启用原仓库其他业务页面。
