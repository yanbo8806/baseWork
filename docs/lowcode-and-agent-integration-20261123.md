**选型结论：保留 MaxKB 免费版，复用 Work 的表单与 BPM，补齐网页发布和业务工具。**

核查日期：2026-11-23。MaxKB 使用已部署的 v2.10.10-lts，固定提交 `5290738e7fe8bea2ce42d7c173e8f04604af595d`。本轮没有购买或启用商业版。

MaxKB 不只有聊天智能体。社区源码含自定义工具、MCP、工具工作流和应用工作流，能把自己的 HTTP API 包装为工具，也能在工作流中引用 MCP 服务。之前 Work 的经营分析、客户跟进演示只有几个固定连接器，是我们第一版适配的范围，并不是 MaxKB 的能力上限。依据：[工具类型源码](https://github.com/1Panel-dev/MaxKB/blob/5290738e7fe8bea2ce42d7c173e8f04604af595d/apps/tools/models/tool.py)、[原生 MCP 节点](https://github.com/1Panel-dev/MaxKB/tree/5290738e7fe8bea2ce42d7c173e8f04604af595d/apps/application/flow/step_node/mcp_node)。

推荐分工：MaxKB 负责知识、模型、智能体与 AI 编排；Work 负责网页、业务接口、租户、权限、数据和审批。同一用户从 Work 进入设计器继续使用已有统一登录。原平台的 FormCreate 设计器此前主要服务表单 JSON/代码生成及内部 BPM 配置，本轮把它接成完整的“设计 → 发布网页 → 匿名填写 → 保存结果 → 条件审批”。

**现在可以直接演示。**

| 入口 | 用法 |
| --- | --- |
| [低代码应用](http://localhost:8080/t/1/form-studio/apps) | 创建应用，选问卷/报名/服务申请模板，添加或修改字段，设置流程后发布 |
| [平台 AI 工作台](http://localhost:8080/t/1/ai-studio/apps) | 点击“可视化搭建”，进入原生设计器查看“收集统计助手（接口演示）” |
| [独立 Work AI](http://localhost:8188/work-demo/) | 独立部署的 AI 工作台；右上角升级、项目地址、手册和论坛入口已隐藏，保留触发器 |

低代码示例有“客户满意度调查（演示）”“活动报名（演示）”“服务申请与审核（演示）”。新建应用会复制模板，用户可自行添加文本、数字、单选、多选、下拉、评分、日期和开关。设置网页标题、说明、颜色与提交提示后，点“保存并发布”，即可复制独立填写链接。填写者不必登录；作者登录后看结果和导出 CSV。修改草稿不会自动改动已发布页面，历史记录保留提交时的字段版本。

服务申请示例中：费用低于 1000 元直接收集；达到 1000 元进入原生 BPM，由演示员工处理。发布时明确告知：外部提交以发布人的授权发起流程。审批不是前端模拟状态，可从既有待办办理，并在收集结果查看状态和流程详情。当前简单流程支持 1–3 人依次审批，以及一个等于/大于等于/小于等于条件。

**让自己创建的智能体调用平台接口。**

1. 在低代码应用的“收集结果”页，点“将收集统计接入智能体”，生成本应用的只读统计连接。
2. 在 MaxKB 原生设计器进入“工具”，创建 MCP 工具，粘贴配置并测试连接。配置中的地址是本机 Docker 网络地址；其他部署需换成引擎可访问的 Work 服务地址。
3. 新建工作流应用，加入 MCP 节点，引用该工具，选择 `get_collection_summary`。把节点结果交给 AI 节点回答，再保存发布。
4. 内置“收集统计助手（接口演示）”已经采用这条原生路径：开始 → 表单统计 → 分析答复。用户可复制、修改、调试这个工作流，或在自己的应用中选择同一工具。

该接口真实查询 Work 的提交数量、进入审批数量及选项分布。选项分布最多取最近 500 份，接口同时返回统计样本量和查询时间。它不把自由填写文本或联系方式交给模型。生成的密钥只授权这一份表单的统计，没有参数可以改查其他应用；重新生成或撤销后旧密钥失效，账号停用或撤销发布权限也会阻止调用。

这是“资源范围的工具凭据”，不是对话用户的个人登录身份。不要把普通用户会话 Token 或全平台管理员 Token 粘贴到智能体配置。需要查询按员工可见的客户/订单时，继续使用此前 Work 的短期运行委托；需要写入业务时，应设计明确的操作接口和用户确认。现有客户跟进演示已经走“生成草稿 → 人工确认 → 原业务服务写入”。后续可按业务扩展工具目录，无需更换 AI 引擎。

**其他开源项目比较。**

| 项目 | 核查结果与建议 |
| --- | --- |
| [FormCreate](https://github.com/xaboy/form-create) / [设计器](https://github.com/xaboy/form-create-designer) | MIT；底座已安装，本轮实际复用，适合表单、问卷、收集页 |
| [AMIS](https://github.com/baidu/amis) | Apache-2.0；最适合下一步扩展数据列表、查询、详情、图表和 API 驱动的业务页面。本轮完成评估，尚未接入 |
| [GrapesJS](https://github.com/GrapesJS/grapesjs) | BSD-3-Clause；适合自由排版的宣传/活动落地页。还需接入自己的数据、权限和发布服务，暂不引入第二套编辑器 |
| [Appsmith](https://github.com/appsmithorg/appsmith) | 社区核心 Apache-2.0，偏内部业务工具；重叠平台较多，需再处理账号及版本功能差异，暂不优先 |
| [SurveyJS](https://github.com/surveyjs) | 问卷运行库 MIT，但可视化 Creator 是商业许可；不把 Creator 当作免费设计器引入 |
| [Flowise](https://github.com/FlowiseAI/Flowise) | 主要开源目录 Apache-2.0，enterprise 和指定文件另有许可；可作为 AI 备选，但不能解决网页搭建问题，也没有因 API 能力换掉 MaxKB 的理由 |
| [Dify](https://github.com/langgenius/dify) | 使用附加条件许可，多租户及前端品牌修改有特别条件；不作为本轮免费替换的首选 |
| [NocoBase](https://github.com/nocobase/nocobase) | 本次核查的 v3 源码使用新的许可协议，包含品牌展示等条件，不能沿用旧版本的许可判断；本轮不引入 |

以上评估对应的固定提交、许可证地址和内容哈希见 [核查证据](lowcode-project-evidence-20261123.json)。仅用于免费技术选型；完整商业交付范围按产品验收后另议。

**实现边界。**

这一版是能运行的表单网页与简单流程，没有把它描述为任意多页面业务系统生成器。复杂页面推荐后续引入 AMIS，并复用本轮的应用发布、版本、权限和接口连接；复杂审批仍可使用现有 BPM 设计器。本轮没有接入 AMIS、GrapesJS、Appsmith 或新的付费服务。演示使用本地模型，模型回答的表达和质量取决于所配置模型。

网页支持匿名填写，但结果查询和设计需要平台登录；发布配置只接受受支持的数据型字段，不执行用户脚本。当前演示地址是 localhost，其他设备使用需要部署到可访问的域名。本次没有发布外网。原版权与许可证仍保留在源码和交付材料中，隐藏升级/项目入口不代表启用付费功能。

**重建与验收入口。**

新增后端源码位于 `app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/forms/`，前端位于 `app/yudao-ui-admin-vue3/src/views/work/forms/`。`scripts/export-lowcode-sources.py` 导出独立补丁；`scripts/apply-lowcode-sources.ps1` 已接入 bootstrap/build。数据库迁移 86、87 已登记到迁移策略，模块名为 `forms`。

平台正常启动并应用迁移后，执行 `python scripts/seed-lowcode-demo.py` 初始化演示模板和权限，不覆盖已经修改的模板；集成 MaxKB 正常启动后，执行 `python scripts/seed-collection-agent.py` 配置原生 MCP 示例。后者会轮换演示问卷的连接凭据，因此作为显式初始化命令，不在每次启动时自动执行。密钥只保存到被忽略的 `.runtime` 和 MaxKB 运行数据库。

接口验收：`scripts/test-lowcode-api.py`；页面验收：`scripts/test-lowcode-ui.cjs`；原生智能体调用：`scripts/test-collection-agent.py`；MCP 权限与撤销：`scripts/test-form-mcp.py`；免费版界面：`scripts/test-maxkb-free-ui.cjs`；统一登录回归：`scripts/test-maxkb-sso-ui.cjs`。验证结果与截图位于 `.runtime/lowcode-*` 以及 `.runtime/maxkb/`。

本轮已通过 Java 构建、前端类型检查及正式构建；17 项表单接口检查、9 项实际浏览器操作检查、9 项 MCP 边界检查、14 项统一登录/原生编辑器回归，以及真实本地模型驱动的 MCP 工作流调用。浏览器验收包含在设计器添加新字段并改名、发布后匿名填写该字段、后台读取并导出，而不是只打开静态页面。费用 100 与 1200 的两次提交分别走收集和原生审批，审批通过结果已返回表单记录。

补充浏览器检查 `scripts/test-lowcode-approval-ui.cjs` 已通过：收集结果显示真实审批状态，点击“查看审批”打开原生详情，能看到提交的申请事项、费用和审批人的处理记录，无浏览器异常。

`scripts/verify-lowcode-sources.py` 已从锁定上游版本按交付补丁顺序重建 4 个后端文件和 6 个前端文件，逐个与当前源码比对一致。独立 MaxKB 演示包已同步免费版界面改动并检查未包含运行密钥。可复核的摘要见 [验收记录](lowcode-verification-20261123.json)。
