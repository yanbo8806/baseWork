# 数据库设计与 SQL 来源

本项目业务初始化 SQL 根据公开 MIT 代码的 `@TableName`、实体字段、类型处理器、枚举和服务查询自行编写；没有使用另行授权的 SQL 附件、第三方数据库导出或真实客户资料。

## 业务表

`10-business-schema.sql` 包含 62 张 CRM、ERP、BPM 业务表，字段契约追溯到 `scripts/generate-business-schema.py` 及 SQL 中逐表记录的源码路径。数据库使用 MySQL 8、utf8mb4、InnoDB，自增 BIGINT 主键、逻辑删除、创建/更新审计字段、tenant_id 和常用查询索引。金额使用 DECIMAL(24,6)，列表类型按实际 TypeHandler 存储为逗号列表或 JSON 文本。

`11-schema-corrections.sql` 记录源码语义校准：未结束商机 `end_status=NULL`；合同/回款初始审核状态为 0。

`12-work-extensions.sql` 新增 3 张关联表：

- `work_customer_link`：CRM 客户到 ERP 客户。
- `work_product_link`：CRM 产品到 ERP 产品。
- `work_business_order`：一个商机到一个销售订单。

这些表只有关联和审计字段，不重建 CRM 或 ERP 实体。跨模块转单在事务中锁定商机与客户，复用原生 ERP 服务计算金额、写入订单明细；租户 + 商机唯一约束防止并发重复转单。自定义 JDBC 查询都显式使用当前认证租户。

## 初始化与演示数据

- 基础系统、字典、菜单、Quartz 来自克隆仓库内的 MIT SQL。
- Flowable 引擎表由其开源引擎在首次启动时按版本建立。
- `20-demo-data.sql`：本项目虚构的 6 个客户、6 位联系人、6 个商机、6 个套餐、8 张订单、4 个商机阶段及跟进示例。
- `21-work-platform.sql`：演示租户、界面菜单与品牌管理入口。
- `22-demo-product-status.sql`：CRM / ERP 状态语义校准。
- `23-disable-upstream-demo-users.sql`：停用本演示环境的原版样例账号，不删除记录。
- `work_schema_migration`：迁移执行记录与 SHA-256，防止重跑覆盖和已应用 SQL 被悄悄修改。

数据只用于当前隔离的演示数据库。后续正式客户部署应调整演示种子策略并使用新的数据库与凭证。

## 下一阶段

增加实际业务所需的字段约束、唯一业务编号、数据库外键/校验评估和版本化升级测试；按企业权限策略完善跨部门统计范围。目前 dashboard 对管理员显示当前租户全部数据，对业务账号仅显示本人负责的数据。
