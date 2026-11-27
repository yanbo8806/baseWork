**AI 应用工作台统一登录**

2026-11-23 已实施并在本机运行。刷新 [平台 AI 应用中心](http://localhost:8080/t/1/ai-studio/apps)，点击右上角“可视化搭建”，直接进入原生设计器，无需再次输入用户名或密码。浏览器允许新窗口时在新页打开；拦截新窗口时在当前页进入。

权限来自平台角色菜单中的“AI 应用工作台 → 应用中心 → 设计与发布应用”，权限码 work:ai-studio:design。平台管理员默认可用。普通应用使用者不会自动获得编辑权限；已有 workdemo 仍只有应用查看与运行权限。给需要搭建应用的角色分配该权限即可。当前演示只绑定租户 1 的独立引擎，新增企业必须先部署并绑定自己的引擎，不能复用当前默认空间。

每位平台用户映射为独立的 MaxKB WORK_SSO 用户，拥有本实例默认工作空间管理角色，没有 MaxKB 全局 ADMIN 角色。保存与发布记录使用该身份；账号管理、密码修改和系统管理员能力不通过这一设计权限开放。原生实例管理员保留作运维恢复用途，不是日常免登录身份。

交接流程为：平台认证当前会话及设计权限 → 后端向绑定引擎申请 60 秒一次性交接码 → 浏览器通过 POST 提交交接码与随机校验值 → 引擎核验并建立当前标签页的会话 → 打开应用目录。交接码只能消费一次。平台访问/刷新令牌不发送给 MaxKB，不放入地址栏；设计器自己的凭据保存在当前标签页，不通过 localStorage 在多个账号标签之间共用。交接响应禁止缓存，浏览器目标保留当前平台的协议和主机名，服务间回查继续走容器网络。

设计器每次 API 或受保护文件请求都会重新检查对应平台刷新会话、企业状态、员工状态、引擎绑定和设计权限。平台正常刷新访问令牌不会打断设计器。平台退出、账号停用、会话过期、租户不可用或撤销设计权限后，接口立即拒绝；已打开的页面在获得焦点或最多约 15 秒的检查中转到“返回工作台”提示。平台服务暂时无法核实时拒绝继续访问。单次设计器会话最长 8 小时，且不超过平台会话剩余有效期。

实现位置：

- [平台交接服务](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioSso.java)：平台会话绑定、权限与实例校验。数据库只保存刷新令牌和回查密钥的哈希。
- [引擎统一登录层](E:/gongju/baseWork/extensions/maxkb-demo/bridge/sso.py)：一次性消费、独立账号映射、工作空间角色及逐请求回查。
- [设计器标签会话](E:/gongju/baseWork/extensions/maxkb-demo/assets/work-sso.js)：当前标签凭据、失效提示及防止 URL 令牌覆盖身份。
- [迁移 85](E:/gongju/baseWork/deploy/mysql/85-ai-studio-sso.sql)：交接会话表与独立设计权限。

2026-11-24 增加 HTTP 穿透适配。`crypto.subtle` 仅在安全上下文可用；普通 HTTP 域名下改用项目已有 CryptoJS 计算 SHA-256，随机校验值仍由 `crypto.getRandomValues` 生成，不降低为普通随机数。浏览器无安全随机数能力时会明确提示并停止登录交接。

当前端口关系：

| 访问方式 | Work 工作台 | Work AI 设计器 |
| --- | --- | --- |
| 本机 | `http://localhost:8080` | `http://localhost:8189` |
| 同主机穿透 | `http://公网主机:39490` | `http://公网主机:39502` |

两条穿透仍分别指向本机 8080 和 8189。外部端口由 `deploy/.env` 中的 `WORK_MAXKB_PLATFORM_PORT=39490`、`WORK_MAXKB_DESIGNER_PORT=39502` 配置；`MAXKB_INTEGRATED_BIND_PORT` 保持 8189。浏览器所在主机及协议由当前平台来源确定，切换同主机穿透域名无需改业务数据库。`localhost:8080`、`127.0.0.1:8080` 与 `[::1]:8080` 保留对应 8189 的本机入口。不同主机或路径前缀的代理不属于当前自动映射方式。

来源与一次性交接码一同由平台后端传入引擎，引擎兑换时必须精确匹配浏览器 Origin；错误来源不会消耗合法交接码。平台提交的来源和浏览器 Origin 不一致时拒绝发码。设计器使用相对路径进入原生页面，顶部/浮动返回入口与会话失效页读取当前标签保存的平台地址，因此不会跳回外部访客自己的 localhost。HTTP 兼容不等于传输加密，正式公网使用应在穿透入口启用 HTTPS。

内部 `work_ai_studio_config.base_url`、`WORK_CALLBACK_URL`、`WORK_SSO_CHECK_URL` 保持容器网络地址；本次不更改引擎绑定、企业数据和权限。`WORK_PLATFORM_HOME` 仅用于没有标签会话时的返回页兜底。独立版不启用统一登录钩子，原有企业登录继续有效。

更新平台容器时必须保留 `scripts/start.ps1` 中的完整 Compose 层（包括 `compose.native.yaml` 的服务主密钥与技能卷），只重建需要更新的服务并使用 `--no-deps`。更新引擎可运行 `docker compose -p work-maxkb-demo --env-file deploy/.env -f deploy/compose.maxkb.yaml up -d --build --no-deps integrated`，数据卷保留。

本次验收包含：一次性交接与重放拒绝、来源/随机校验拒绝、平台账号映射、无全局管理员权限、应用目录访问、访问令牌刷新、退出即时失效、员工授权/撤权、跨租户拒绝和过期拒绝。浏览器实测一次点击进入、真实保存/发布、标签页凭据隔离、无令牌 URL、退出提示以及无 JavaScript 异常。验证记录在 .runtime/maxkb/sso-protocol-verification.json 与 sso-ui-verification.json；源码补丁、编译和交付包随本次更新同步。

穿透专项回归运行 `node scripts/test-maxkb-http-sso-ui.cjs`：以非 localhost 的普通 HTTP 域名、本地测试转发 39490 → 8080 和 39502 → 8189，验证浏览器真实缺少 `crypto.subtle` 时的登录、工具目录、工作流画布、退出失效与返回原平台。该回归不会接触未知公网穿透服务；实际公网地址未提供时，不能据此宣称已验证公网链路。
