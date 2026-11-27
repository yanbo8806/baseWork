**Work AI 双版本演示交付**

补充：免费版界面清理、原生 MCP 业务接口示例，以及表单网页/问卷/条件审批能力见 [低代码与智能体接入说明](lowcode-and-agent-integration-20261123.md)。

日期：2026-11-23。独立部署版与平台集成版共用一个定制镜像，使用不同的数据库、文件卷、管理员密码、应用和知识库。MaxKB 固定为 v2.10.10-lts，镜像摘要为 sha256:f97a991e5b93713357d04f0f5a92ad0f6f8b54c254a2cd8119fc8a4358cee2fe。演示使用本机 Qwen3 4B Instruct 模型，不依赖当前不可用的原在线模型连接。

2026-11-23 更新：平台集成版已支持统一登录。从平台“AI 应用工作台”点击“可视化搭建”即可使用当前平台账号进入设计器，无需输入第二套账号密码。设计器权限由平台“设计与发布应用”权限控制；工作流保存和发布已实测。详见 [统一登录说明](E:/gongju/baseWork/docs/maxkb-sso.md)。

| 版本 | 入口 | 主要演示内容 |
| --- | --- | --- |
| 独立部署版 | [打开 Work AI 工作台](http://localhost:8188/work-demo/) | Work 品牌入口、三套应用、真实知识检索、原生可视化搭建与发布 |
| 平台集成版 | [打开平台 AI 应用中心](http://localhost:8080/t/1/ai-studio/apps) | 沿用平台登录、模块和岗位权限，真实经营查询、客户草稿确认入库、个人运行记录 |
| 集成引擎管理 | 从 [平台应用中心](http://localhost:8080/t/1/ai-studio/apps) 点击“可视化搭建” | 当前平台账号自动进入，编辑流程、知识和模型；系统账号与权限仍由 Work 管理 |

独立版用户名为 admin，随机密码保存在 [独立版本机配置](E:/gongju/baseWork/.runtime/maxkb/standalone-private.json)。平台集成版日常使用统一登录；[集成引擎本机配置](E:/gongju/baseWork/.runtime/maxkb/integrated-private.json) 中保留运维恢复账号。平台继续使用原有账号，位置见 [平台本机账号](E:/gongju/baseWork/.runtime/demo-accounts.json)。这些文件含密钥，仅留本机，不能放进客户交付包。

**独立部署版如何演示。**

1. 打开独立工作台，进入“企业制度与产品助手”，问“出差报销应该在几天内提交，需要哪些材料？”系统真实检索演示资料，回答 10 个工作日及所需附件。查看知识来源可追溯到文档和分段。
2. 返回工作台，打开“经营分析助手”，输入自己的材料或使用应用开场白中的虚构经营样例。此版不读取当前 Work 的客户和订单。
3. 打开“客户拜访整理助手”，输入一段拜访笔记，得到可核对、可复制的草稿。独立版不会自动写入 Work CRM。
4. 点击“查看编排”，使用独立管理员登录。可看到“开始 → 企业知识检索 → 分析与答复”等真实节点。原生编辑器保留复制、修改、调试、保存和发布能力，原生知识库也可上传及维护资料。

演示知识库包含自主编写的差旅报销、客户资料管理、设备试用和售后登记说明，内容明确标记为虚构。独立入口是 Work 定制页面；流程设计器、知识库和执行引擎复用 MaxKB。品牌素材位于 [定制前端素材](E:/gongju/baseWork/extensions/maxkb-demo/assets/index.html)，当前为构建时定制。

**平台集成版如何演示。**

1. 使用平台管理员或 workdemo 登录，进入“AI 应用工作台 → 应用中心”。平台租户 1 已绑定集成引擎；其他企业未自动开通或复用这个引擎。
2. 运行“企业制度与产品助手”，查看答案、引用资料和节点记录。
3. 运行“经营分析助手”。流程中的“业务数据”节点会实际回调 Work，按当前员工权限查询客户、商机和订单。结果显示真实调用标记及执行记录，模型建议仍需人工核对。
4. 运行“客户拜访整理助手”，选择有权查看的客户并输入笔记。运行结束后只有草稿，数据库还没有新增跟进记录。修改草稿、选择下次联系时间后，点“确认保存到 CRM”，才通过原业务服务写入一条客户跟进。返回的记录编号可以核实；重复确认不会再次创建。也可放弃草稿。
5. 在原 AI1 专家会话中选择新增的“企业应用助手”，询问报销制度。它实际调用 askWorkKnowledge，再引用 MaxKB 的结果和运行编号；原平台工具日志可查看调用结果。

业务写入的演示验收已在虚构客户数据中创建一条带“AI工作台联调演示”标记的跟进记录。具体编号保存于 [接口验证记录](E:/gongju/baseWork/.runtime/maxkb/platform-verification.json)。正常演示可选择“放弃草稿”，或明确需要时确认新增记录。

**本次完成的工程。**

| 位置 | 实现 |
| --- | --- |
| [MaxKB 定制层](E:/gongju/baseWork/extensions/maxkb-demo/Dockerfile) | 固定镜像、Work 品牌入口、真实工作流模板、可信调用桥、受控业务节点 |
| [Java 适配服务](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioService.java) | 异步队列、幂等请求、用户/租户归属、当前权限复核、短期回调凭据、业务草稿确认 |
| [平台应用页](E:/gongju/baseWork/app/yudao-ui-admin-vue3/src/views/work/ai-studio/index.vue) | 三套应用、输入、运行状态、历史、引用、节点记录及确认表单 |
| [AI1 工具扩展](E:/gongju/baseWork/app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/aistudio/WorkAiStudioTools.java) | 绑定指定专家，把知识工作流作为原生专家工具使用 |
| [数据库迁移](E:/gongju/baseWork/deploy/mysql/83-ai-studio.sql) | 引擎配置、运行记录及权限菜单；84 迁移校正绝对根路由 |
| [演示编排](E:/gongju/baseWork/deploy/compose.maxkb.yaml) | 本地模型、独立实例、集成实例；两个实例分别持久化 |
| [源码补丁导出](E:/gongju/baseWork/scripts/export-maxkb-sources.py) | 导出 AI 应用工作台及统一登录的 4 个 Java 文件与 2 个 Vue/TS 文件，不覆盖其他补丁或暂存状态 |

MaxKB 的回调凭据仅在服务端缓存和调用 Header 中传递，不进入提示词、画布参数或公开响应。Work 只保存其哈希，并限定运行状态、时间、企业、员工和连接类型。模型不能指定执行用户，也不能自动触发 CRM 确认。员工撤权后，后续查询、结果读取和提交会重新验权。

本轮调用每次建立独立运行，不把共享应用 Key 当成员工身份；集成桥使用服务端确定的员工映射，模板关闭长期记忆。运行结果仅创建人可读。设计器内直接调试含业务节点的流程时，缺少 Work 运行上下文会明确拒绝，需要从平台应用页运行。

**启动、停止和独立交付包。**

当前两种演示服务均由 Docker 运行。重启双版本演示：

    powershell -ExecutionPolicy Bypass -File scripts/start-maxkb-demo.ps1

此命令要求更新后的 Work 后端已经启动，再初始化演示实例、绑定平台和专家。修改定制镜像后使用 -Build。停止 AI 演示并保留数据：

    powershell -ExecutionPolicy Bypass -File scripts/stop-maxkb-demo.ps1

单独给其他机器使用的包位于 [独立演示包](E:/gongju/baseWork/deliverables/maxkb-demo-20261123/standalone/README.md)，包含安装器、定制源码、模板、原许可证和约 2.5GB 的本地模型文件。首次运行按固定摘要下载容器镜像，需网络；没有打包当前客户数据库、密码或平台业务数据。模型文件已按特定路径忽略 Git 提交。

在该目录执行：

    python manage.py start
    python manage.py status
    python manage.py stop

可用 --port 更换端口，--instance 指定实例目录，--model-file 指定模型文件。请持续使用同一实例路径及所选参数。此包不依赖 Work Java/MySQL 或 Work 的 Docker 网络，建议至少 16GB 可用内存。实例目录与容器数据卷一起保留；停止不会删除数据。

源码重建流程已接入 bootstrap/build 的 apply-maxkb-sources.ps1。模块配置沿用 sync-module-catalog.py，数据库走现有不可变迁移流程。未提交 Git、未发布外网，已有 8180/8190 客户实例继续运行。

**验收范围与演示边界。**

- Java 全模块依赖构建、前端类型检查与正式构建。
- 20 项真实引擎/业务接口检查：包含知识引用、真实连接器、仅草稿不入库、确认写入、幂等、跨账号/租户拒绝和配置权限。
- 9 项补充边界检查：包含两个引擎拒绝未认证调用、集成公开目录不提供匿名对话链接、员工客户范围、运行中撤权和结束后票据失效。
- AI1 实际执行 askWorkKnowledge，原工具日志记录了返回的知识片段和运行编号。
- 浏览器验证覆盖独立问答、原生画布保存与发布、平台应用页、草稿生成/取消和小屏布局。页面与结果截图保存在 .runtime/maxkb/。
- 独立交付包使用全新实例目录、数据卷和网络安装，并执行真实知识问答；重启后已确认原会话、3 个已发布应用和 5 个知识分段保留。临时验收实例已停止，8188/8189 演示实例保持运行。

本版按演示目标实现：一平台演示租户绑定一个引擎，独立版与集成版分开。运行状态采用异步任务加轮询，平台页尚未实现逐字流式输出；原生独立对话页使用 MaxKB 流式输出。集成设计器已使用平台统一登录，独立安装版继续保留自己的企业登录。新的行业流程可继续搭建，但 OCR/质检审批、多租户自助供给、计费、集群、自动升级和完整灾备不在本轮已验收范围。原有在线模型连接未被覆盖；新增演示使用独立本地模型配置。商业授权边界按用户要求留待产品评审后再讨论。
