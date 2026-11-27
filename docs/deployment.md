# 部署与日常开发

## 公开仓库补充（2026-11-27）

全新克隆后，先运行 `scripts/bootstrap.ps1` 还原固定的五个上游工程和 OCR 源码。bootstrap 优先校验并应用 `public-source-lock.json` 中的完整 Work 补丁，不重复叠加旧阶段补丁。然后安装 `scripts/requirements-demo.txt` 中的 Python 依赖，再按下文构建与启动。

公开仓库不含本机密码、模型、数据库、构建产物和 `deliverables/`。本地文旅大屏 `extensions/tourism-dashboard/` 因素材再分发条件未确认而不公开；build 在该目录缺失时跳过它，其余大屏工程仍提供。相关旧文档中的文旅页面仅对应原开发工作区。一体机/MaxKB/BI 等扩展有独立准备步骤，不能仅依赖基础启动自动完成。

当前项目入口、第三方来源与公开范围以根目录 README 为准；以下版本号与验收结果为原开发环境记录。

2026-11-03新增OCR本地服务：先运行scripts/setup-ocr.ps1一次下载已固定的Xiaomi BF16与PP-DocLayoutV3；start/stop包含compose.ocr.yaml。OCR占用CPU，不使用本机GT1030；模型/worker不公开宿主端口。工作区、数据位置与限制见 [Xiaomi OCR](xiaomi-ocr.md)。

2026-11-02 新增：独立消费者商城 http://localhost:8080/mall/?tenantId=164；手机局域网使用 http://电脑IP:8081/mall/?tenantId=164。原移动工作台仍为 8081 根路径。首次初始化新商城会员需安装 scripts/requirements-demo.txt 中的 bcrypt。bootstrap/build/start 均已包含商城和文旅产物；入口与步骤见 [报表与商城演示](report-mall-demo.md)。没有新增公网监听端口或真实支付渠道。

全模块版本新增 GoView 前端与 A/B/C 能力租户，操作和边界见 [模块启用](module-enablement.md)。build/start/bootstrap/export 已纳入 GoView。当前服务仍为 13 个，GoView 由已有 Nginx 提供，不额外占端口。

当前原生能力版的完整入口、服务与演示范围见 [native-delivery.md](native-delivery.md)。旧的两文件 Compose 仅描述初版，日常请用 `scripts/start.ps1` / `scripts/stop.ps1` 管理全部服务，包括新增时间 MCP。

## 已验证环境

Windows + Docker Desktop 26.1.1 / Compose 2.27.0；JDK 17.0.18、Maven 3.8.6、Node 24.19、pnpm 10.33、Python 3.11。后端 Spring Boot 3.5.15；前端 Vue 3.5.34 / Element Plus 2.13.7 / Vite 8.1.4。

运行镜像：MySQL 8.0.46、Redis 6.2.24、Eclipse Temurin 17 JRE、Nginx。Compose 与 Dockerfile 已锁定镜像摘要，Java 和前端使用上游实际依赖版本，不自动升级。

## 本机一键启动

```powershell
.\scripts\start.ps1
```

脚本会检查构建产物、生成本机配置、启动数据库、逐项应用迁移、构建 API 镜像、启动全部容器并设置演示账号。若当前工作区没有前端 dist 或后端 jar，会先构建源码。首次启动用较长的健康检查等待，Java 和数据库初始化成功后才让 Nginx 开始提供完整服务。

```powershell
.\scripts\start.ps1 -Build  # 修改源码后重新构建
.\scripts\stop.ps1          # 停止，保留数据
docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml ps
docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml logs --tail 100 api
```

工作台默认绑定 `127.0.0.1:8080`；API `127.0.0.1:48080`；MySQL `127.0.0.1:13306`；Redis `127.0.0.1:16379`。独立 uni-app H5 已交付在 `0.0.0.0:8081`，手机用本机局域网 IP 的 8081 端口访问。原生网关 MQTT / HTTP 绑定本机 1883 / 8092；Milvus、IoTDB、嵌入和视频服务只供容器内部访问。

## 配置与持久化

新增时间 MCP 服务与 3 位实际工作助手，日常仍使用同一套启动/停止脚本。`prepare-mcp-runtime.py` 自动生成并保留 `WORK_CONNECTOR_MASTER_KEY` 与 `WORK_TIME_MCP_TOKEN`；百度、企查查凭据在页面配置。备份数据库时同时保管原 `deploy/.env` 中的主密钥。详见 [MCP 助手配置](mcp-assistants.md)。

- `deploy/.env`：由 `.env.example` 首次生成，数据库密码独立随机生成。
- `.runtime/demo-accounts.json`：首次登录后生成管理员/业务演示账号密码，管理员原始默认密码会更新。
- `work-workbench_mysql-data`：所有基础和业务数据库。
- `work-workbench_redis-data`：Redis 持久化。
- `work-workbench_api-logs`：容器 API 日志。
- `branding/current.json`、`branding/history/`、`branding/uploads/`：文件持久化，API 可写，Nginx 只读挂载。

已有 `.env` 不会被初始化脚本覆盖。已应用的迁移通过文件名和 SHA-256 锁定，修改已应用文件会报错；升级需要新增 SQL 迁移。演示数据只在首次迁移时插入，重启不重新填充。不要执行 `docker compose down -v`，该命令会删除持久卷。

SQL 文件由 `.gitattributes` 固定为 LF，避免 Windows / Linux 检出时换行变化导致迁移校验和不一致。

## 手工部署与 Linux

下列步骤为初版记录，原生能力版还需 `compose.ai.yaml`、`compose.h5.yaml`、`compose.native.yaml`、`compose.video.yaml`。Windows 的完整顺序已经包含在 `scripts/start.ps1`：先准备模型/视频和数据库，再启动主服务，最后通过原生接口初始化资源并启动虚拟设备。不得仅用初版两文件启动启用了 IoT 的新后端。

从当前代码构建好 jar / dist，安装 Python 3、Docker Compose 后：

1. 复制 `deploy/.env.example` 为 `deploy/.env` 并设置随机密码。
2. 复制 `branding/presets/work.json` 为 `branding/current.json`。
3. `docker compose --env-file deploy/.env -f deploy/compose.yaml up -d --wait mysql redis`
4. `python scripts/migrate.py`
5. `docker compose --env-file deploy/.env -f deploy/compose.yaml -f deploy/compose.full.yaml up -d --build --wait`
6. `python scripts/setup-demo-accounts.py`

生产交付前替换演示数据初始化策略、配置 HTTPS、备份和企业权限。当前脚本定位为本地研发与演示部署。

## 本机开发

后端可以用 `scripts/start-api.ps1` 在本机启动，编译 jar 会复制到 `.runtime/work-api.jar`，避免 Windows 上运行中的 jar 锁住 Maven 打包目标。此方式与完整容器中的 API 占用同一端口，不同时启动。使用 `deploy/compose.web.yaml` 的 Nginx 配置会代理到宿主机。

前端在 `app/yudao-ui-admin-vue3` 运行 `pnpm exec vite --mode work --port 5180`；该端口的 `/admin-api` 代理到 API、`/branding` 代理到 Nginx。修改品牌文件无须重新构建。

## 网络

企业入口支持 /t/租户编号/login，以及基座的租户绑定域名；同一域名下不同租户会话隔离。Nginx 使用现有 SPA fallback 提供 /t/ 路由，API 与静态资源仍使用统一绝对路径。正式绑定企业域名还需配置 DNS、HTTPS 与代理入口。共享的入口解析实现位于 extensions/tenant-session/，PC 与 H5 构建均引用它，交付源码时应一并保留。

用户提供的 HTTP / SOCKS 代理为 `127.0.0.1:61500`。Git 下载使用一次性 `git -c http.proxy=http://127.0.0.1:61500 ...`，没有改动全局 Git 代理。若需给 Docker 容器使用宿主机代理，地址应为 `host.docker.internal:61500`，不能用容器内部的 127.0.0.1。

## 已解决的问题

- 2026-11-02：Milvus 2.6 本地 JSON 索引元数据引用相对的 files 路径，重建容器后检索失败；start-milvus.sh 在启动前将 /milvus/files 连接到既有持久目录 /var/lib/milvus/data。已用容器重建及四个知识库检索验证，不删除集合或重建业务数据。
- 2026-11-02：补齐 Nginx 的 /doc.html、/webjars/、/v3/api-docs 代理，原生“API 接口”页能够显示文档，不再落到前端 SPA。
- Docker Desktop 初始未运行，启动后验证本机镜像与资源。
- 原版默认开放演示身份绕过，项目 profile 已关闭 mock token。
- 上游源码基础 SQL 不含 CRM / ERP 业务表；新增 62 张自有 DDL 和 3 张关联扩展表。
- CRM 产品状态为 `1=上架`，ERP 为 `0=启用`；演示种子分别处理。
- 商机 `end_status=NULL` 表示未结束，不能用 0 代替。
- Windows 运行 jar 导致 Maven 无法重命名，改为运行独立 jar 副本。
- Linux 的临时文件默认权限为 0600，品牌原子保存时显式设置公开配置文件为 0644，确保 Nginx 的非 root 用户可以读取；品牌历史不通过 Nginx 暴露。
- 前端首次类型检查缺少插件生成的 auto-import 声明，改为构建也生成真实类型声明。
- 已关闭第三方统计、原版推广链接和未配置的登录方式；仅展示当前启用的业务模块。

## 第二阶段新增服务

`start.ps1` 现启动六个服务，包含 `compose.ai.yaml` 与 `compose.h5.yaml`。H5 默认监听 0.0.0.0:8081 供同局域网手机演示，PC/API/模型管理端口仍绑定本机。可将 H5_BIND 改为 127.0.0.1 限制本机访问。模型本体保存在 .runtime/models，首次下载后本地校验复用。参考 phase2-demo.md。

H5 独立构建：进入 app/yudao-ui-admin-uniapp，运行 `node scripts/build-work.mjs`；类型检查 `pnpm exec vue-tsc --noEmit -p tsconfig.work.json`。原始工程保持不动，专用入口是 work-src。
