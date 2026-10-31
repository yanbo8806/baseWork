# 仓库评估与首版范围

评估日期：2026-10-31。原开发计划保留在项目根目录。

## 已核验的上游

| 工程 | 分支 / 提交 | 许可 |
| --- | --- | --- |
| YunaiV/ruoyi-vue-pro | master-jdk17 / da0d2a6ca2b83f7b60fe1943845fa5ea266cddd3 | MIT，保留原许可与版权声明 |
| yudaocode/yudao-ui-admin-vue3 | master / f6d3a83d2d3a553afaf08d863e88fe5cf7450fc8 | MIT，保留原许可与版权声明 |

后端版本为 2026.09-SNAPSHOT，Java 17、Spring Boot 3.5.15。本机 JDK 17.0.18、Maven 3.8.6 可用。前端实际 package.json 要求 Node >=20.19、pnpm >=8.6，使用 Vue 3.5.34、Vite 8.1.4、Element Plus 2.13.7、TypeScript 6.0.3；本机 Node 24.19、pnpm 10.33 可用。以实际构建文件为准，README 中较旧的版本表不作为锁定依据。

官方部署示例使用 MySQL 8.4、Redis 7.4。原连接配置兼容 MySQL 8.x；本机已有 MySQL 8.0、Redis 6.2 镜像，先使用现有镜像验证基础模块，并记录实际镜像摘要。Docker Desktop 26.1.1 / Compose 2.27.0 已启动。

## 模块映射

| 需求 | 上游实现 | 首版处理 |
| --- | --- | --- |
| 登录、账号、角色、部门、菜单、租户、日志 | system + infra，默认启用 | 保持原生认证、权限和租户隔离 |
| 客户、联系人、线索、商机、跟进、合同、回款 | crm（依赖 bpm） | 验证基础系统后启用，避免重复建表 |
| 产品、销售订单、库存、采购、财务 | erp | 优先复用原生产品与销售订单 |
| 工作流 | bpm / Flowable | 随 CRM 依赖启用 |
| AI 对话、模型、知识库、工作流 | ai / ai1-springai | 两条实现择一；经营数据分析需后续编写授权统计适配，模型地址和密钥尚未提供 |
| IoT 产品、设备、规则、遥测 | iot-biz + 独立 iot-gateway | 存储和网关需单独评估，初版设备演示可使用模拟适配 |
| H5 | 独立配套 uni-app 仓库 | 后续复用统一后端接口；管理后台的响应式布局不等于完成独立 H5 |
| 企业品牌定制 | 标题、Logo、主题目前分散 | 增加运行时品牌包及一键切换，保留权限与业务标识 |

## 启动策略

1. 先编译原版后端和前端，MySQL / Redis 使用独立的 work-workbench Compose 项目和持久卷。
2. 验证原生登录、权限菜单、用户查询；不连接已有业务数据库。
3. 添加项目配置、品牌层和需要启用的原生业务模块，分别构建和回归验证。
4. 整理完整 Compose、启动脚本、演示账号、品牌包使用说明及已知限制。

前端 `pnpm install --frozen-lockfile`；后端 `mvn -B -ntp -DskipTests package -pl yudao-server -am`。不升级上游依赖。

官方入口：https://doc.iocoder.cn/quick-start/ ，前端：https://doc.iocoder.cn/quick-start-front/ 。已读取上游 README、LICENSE、pom.xml、package.json、锁文件、应用配置与 Docker Compose。

## 授权交付注意项

MIT 允许修改与再分发，但上游版权、许可证随代码保留。前端依赖包含 dhtmlx-gantt（需要单独核查 GPL / 商业许可）；未完成逐项依赖审计前不将整个依赖树标记为已完成商用审核。企业 Logo、商标和企业授权协议由实际授权方提供。本阶段不引入 Dify、ThingsBoard、Superset。

进一步核验发现：官方 CRM / ERP 功能开启页的配套 SQL 附件有独立限制，原文“该 SQL 仅芋道星球成员可使用和商用”。此附件不在已克隆的 MIT 仓库内。用户最终要求不依赖附件，自行编写 SQL 并跑通。已根据公开 MIT 实体和业务接口编写 62 张业务表与 3 张 Work 关联表，启用 CRM / ERP / BPM，完成接口闭环验证。未下载受限附件。
