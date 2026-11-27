# 普通版（单企业私有部署）与 SaaS 共用主线

普通版与 SaaS 版使用相同 Java 后端、PC 前端、业务服务和数据结构。不维护普通版业务分支，不删 tenant_id，不关闭 yudao.tenant.enable。

普通版从服务端 /work/deployment 读取运行模式，登录不选企业，入口不带 /t/。服务端固定唯一企业，拒绝其他 tenant-id、visit-tenant-id、租户/套餐管理和菜单写入。员工、角色、部门、品牌和所购业务照常使用；不是只隐藏菜单。客户管理员为 tenant_admin，不是平台 super_admin。

## 每次发布（开发方）

正常构建主线后运行：

    python scripts/package-release.py --version 2026.11.08.1 --output E:/releases/work-2026.11.08.1

发布包包含公共程序、清洁初始化结构、按相同顺序生成的迁移、操作工具与校验清单。不复制本机数据库、部署.env、客户账号/密钥、当前品牌或上传文件。示例页面和参考大屏素材仍需按实际产品确认商业授权。

## 首次给客户安装

依赖 Docker Compose 和 Python 3.11+，不需要 Java/Node/npm 或编译源码。发行包与客户目录分开保存：

    python E:/releases/work-2026.11.08.1/manage.py install --instance E:/customers/acme --company 示例企业 --modules screen,crm --port 8180

创建专属容器项目、MySQL/Redis卷、新管理员随机密码和空白业务数据。默认只监听127.0.0.1；公网交付另配置域名/HTTPS、防火墙、备份策略。初始密码仅写客户目录bootstrap-admin.json，不打印；首次登录后修改。内网或反向代理地址可用--public-url设置；--bind 0.0.0.0会监听网络，请仅在明确需要时使用。

当前基线部署包含API、PC页面、数据库和缓存。ai1与iot还需要模型/向量库/硬件网关等专属服务，安装工具会拒绝把它们误当作四容器即可交付的模块；后续可增加服务组合而不复制业务代码。支付、公众号等外部账号由客户自行配置。

客户目录不进入源码仓库：installation.json为版本/模式/模块配置，private-env.json为数据库和缓存密钥，branding为客户素材；数据库和普通上传文件保存在独立数据库卷。发布包校验用于发现损坏，不是防篡改商业授权。

## 后续升级

把新发布包放到新目录，然后运行：

    python E:/releases/work-2026.11.09.1/manage.py upgrade --instance E:/customers/acme

自动停当前企业web/API、备份数据库与客户文件、验证安装身份和历史迁移、执行新增迁移，再切换程序并检查健康。已开通模块中的新功能/修复自动进入；新模块不自动加入。员工自定义角色只保留原权限子集，企业管理员随已开模块更新。客户名称、密码、品牌、业务记录、外部密钥不重置。

升级失败会停止并保留备份，不自动用旧程序接新数据库、不自动删数据重装。按失败原因修复后重试同一发布；若迁移仅部分完成，先核对备份和数据库，不能盲目重复非幂等DDL。成功版本记录在work_release_history，新版本若额外要求依赖模块会先停止提示明确配置，不默默扩大授权。回退涉及数据库兼容性，需维护人员按备份恢复到独立实例核验后再切换。

初始数据库迁移已完整执行、仅应用启动失败时，可用resume继续启动；初始化结构只完成一部分时会拒绝自动重建，需维护人员核对。本版就绪检查等待全部启动初始化完成，而非仅检查HTTP端口。未启用物联的基线关闭时序存储初始化，不会要求连接不存在的IoTDB。

    python manage.py status --instance E:/customers/acme
    python manage.py backup --instance E:/customers/acme
    python manage.py stop --instance E:/customers/acme

stop不删除容器卷。禁止使用docker compose down -v作为升级操作。

## 新功能如何同步

1. 在原SaaS主线实现业务功能和修复，普通版不复制文件。
2. 新模块加入deploy/modules.json；仅该模块需要的服务另列交付依赖。
3. 数据库变化新增deploy/mysql迁移，不改已发布迁移。deploy/migration-policy.json显式声明common（两版共用）、demo（普通版跳过）或schema-and-navigation（只保留结构/菜单）；未知迁移会阻止发布。
4. 构建一次，两种模式回归：登录、授权、业务保存和升级前后数据不变。
5. 用不可变版本目录交付；客户只换版本，不合并代码、不覆盖客户配置。

目前不包含自动收费、签名License、自动跨版本数据库回滚，也不把控制本机源码/服务器的管理员视为无法改版本。普通版与SaaS版的许可范围仍应在合同中明确。

## 本机验收（2026-11-08）

已生成2026.11.08.1发布包，位于.runtime/standalone/releases/2026.11.08.1。使用同一份前后端产物完成：

- 全新安装：独立MySQL/Redis卷，只初始化一家企业和一个随机密码管理员，无上游演示账号、业务记录或外部凭据。
- 跨版本升级：客户修改密码、品牌、独立大屏数据及只读角色后升级，全部保留；新增67号公共迁移执行一次，版本校验写入work_release_history。
- 普通版页面：账号登录无需企业选择、无租户管理/切换入口，原CRM/ERP/大屏接口可用，跨企业请求和SaaS管理接口被拒绝。
- 同一发布包的SaaS模式：在独立验收数据库上保留企业选择、/t/路径、登录及模块页面。没有切换或写入当前8080 SaaS实例。
- 验收覆盖18项Java测试、12项共享入口测试、8项发布工具测试；20项升级前API、23项升级后API、13项普通版页面、15项安装/数据核查及6项SaaS模式页面检查。类型检查和构建通过。证据在.runtime/standalone/内的JSON与日志。

本机普通版预览：http://localhost:8180/login。它是独立QA安装，不是客户生产环境，修改后的验收登录凭据仅保存在.runtime/standalone/acceptance-account.json。额外的新装/双模式测试服务验收后停用，数据库卷和备份保留用于恢复。

源码复现顺序为底座 → 独立大屏 → deployment版本策略补丁。bootstrap/build已调用apply-deployment-sources.ps1；verify-deployment-source-patches.py验证整个组合。后续修改重叠文件时刷新相应补丁并重跑组合验证，不能把相同修改重复打进两个层。用户已有无关改动未批量导出。

## 大屏数据升级（2026-11-09）

2026.11.09.1已通过同一发布包升级本机8180普通版，8080 SaaS使用相同前后端产物。新增68号common迁移将原大屏JSON数据拆分为数据集、指标、图表点和列表表；原实例、账号密码、品牌、自定义角色和业务版本均保留。普通版升级工具自动备份并记录版本，已通过23项升级API检查与12项大屏浏览器回写检查。

迁移本身不添加示例。应用户要求，仅在本机预览另建“客响运营大屏（独立数据演示）”，可在/screen/instances管理，用户先前保存的实例没有被覆盖。后续客户升级到该版本同样只迁移其原有数据，不复制此演示。
