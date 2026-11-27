# 小米 OCR 与商城体验优化

2026-11-03，本机交付。

## 商城是不是原版

不是原版完整商城皮肤。原仓库为 yudao-mall-uniapp，原有 pages/sheep 等目录保留；现运行的是 work-src 中为本工作台制作的独立 uni-app H5，商品、规格、收藏、会员、购物车与订单使用同一套原生后端。

这次在精简版上补充：桌面宽屏首页、分类侧栏、会员区域、三套可切换专题、商品卖点/参考价、近期搜索、价格升降序、原生收藏和收藏列表、详情相关推荐、订单状态标签。手机端保留触摸布局，360/390/430/1024/1440宽度检查通过。保留25件现有商品及库存，不更换后台数据。

入口：[A企业商城](http://localhost:8080/mall/?tenantId=164)。本地商品图仍是原创示意插画，不声称商品实拍或实际商品承诺。未启用真实付款、物流和发货。

## OCR 入口与操作

[AI智能中心 → 图片与资料整理](http://localhost:8080/t/1/ai1/ocr)。页面有“采购清单”和“归档规范”两份虚构样例，可不准备材料直接体验。

1. 上传 PNG/JPG/WebP/PDF，单文件最多16MB、图片最多1600万像素。
2. 选择资料转 Markdown、图片转表格、提取关键信息或图片问答。
3. 印刷材料优先“版面分析”；手写/复杂背景可选择“整页识别”。版面未安装时不擅自降级。
4. 任务后台执行，列表显示排队/识别/完成/失败；可以取消，刷新后任务保留。
5. 结果可预览、对照原图、复制、下载 Markdown/JSON。表格新增“导出 Excel”：下载真正的 .xlsx，保留OCR原文中已识别的跨行/跨列合并，每张表格分别放到“表格1、表格2……”工作表，附带识别说明。原有CSV和表格ZIP继续保留。

PDF每次明确处理前1–5页；输出提示原PDF页数和处理页数，未处理页不冒充完成。Excel与页面预览从原始HTML表格还原合并，CSV仍为平面网格。历史识别结果无需重跑OCR即可导出。没有合并标记的结果不根据空白猜合并；范围重叠或过大时明确报错。数字保留可用的数值与小数位，编号、前导零及长数字保留文字；不重算合计、不执行识别文本中的公式或外链。

## 真实模型和已测效果

使用用户提供的官方 SKILL.md 及其运行技能。用户消息里的 Xiaomi-OCR-0GitHub / Xiaomi-OCR-0Agent 是链接文本粘连，实际代码来自 xiaomi-research/Xiaomi-OCR-0，固定 b1a9bb4c07060c453785e9151715ccda6b96f0b1；模型卡当前链接到 SeerRay-Lab/Xiaomi-OCR-0。

本机GT1030仅2GB显存，使用已有Ollama 0.40.13容器的CPU BF16后端，longwayxu/xiaomi-ocr-0:bf16，包括约1.56GB文本权重和207MB视觉投影；下载均做SHA-256核验。版面模型为PP-DocLayoutV3，PaddlePaddle 3.2.2 / PaddleX 3.4.2 CPU执行，模型版本与哈希固定。

直接复用上游 MCP 的 ocr_image / ocr_pdf / kie_image / vqa_image 函数。提示词、图片/PDF处理、裁切、OTSL表格与Markdown组装仍由上游实现负责，工作台只增加任务队列、权限隔离、展示和导出。

实际验证：中文采购表识别出无线键盘2×239=478、保温杯3×99=297、手账本5×79=395及合计1170，耗时约58秒；归档规范图片约46秒。另验证整页图片、字段JSON、图片问答、两页PDF只取第一页并提示页数。速度仅代表本机样例，长文档/复杂公式可能更慢，任务上限10分钟。

Ollama路径是官方标注的实验性后端。BF16不代表与Hugging Face/vLLM输出完全一致，尤其公式、日期和金额必须人工核对；不承诺100%准确。

## 专家会话与隐私

原生专家列表新增“图片与资料整理专家”。聊天模型沿用既有DeepSeek配置，负责引导、状态说明和按请求整理；OCR识别本身由本机Xiaomi模型完成，不把聊天模型伪装成OCR模型。

聊天入口已验证实际状态调用和审计记录；当前聊天供应商有时回复较慢，流式连接可能先超时，后台完成的回复仍会保留。现场图片转表格/Markdown优先使用专用OCR工作区，不依赖聊天服务速度。

专用OCR页面的文件和识别全在本机完成，不会自动把资料发送给DeepSeek或外部OCR。专家会话查询状态只发状态；如果用户明确要求在会话里整理某份已识别任务，则该任务的识别文字会进入当前聊天模型上下文。敏感文档建议直接在OCR工作区核对和下载。

模型监听在容器回环地址。worker与模型共享私有网络命名空间；没有发布宿主端口。worker要求私有服务凭据与可信的租户/用户头，浏览器只访问Java鉴权API。源文件、结果和列表均按用户与租户过滤；商城租户没有AI套餐不能访问OCR。图片不进入URL、访问日志或源码，Markdown预览移除脚本、图片、外链和样式。

持久化：.runtime/ocr/state 保存任务数据库和原始上传，.runtime/ocr/models 保存模型，.runtime/ocr/cache 保存版面权重。服务重启保留完成结果，将未完成任务标为中止；不自动重复识别。当前每账号最多200个任务，全局最多8个待执行任务，一次执行一个，保护本机资源。未自动删除用户资料。

## 部署与复现

日常仍用 start.cmd / stop.cmd，新增 compose.ocr.yaml。第一次在新机器安装先运行 scripts/setup-ocr.ps1，可传 -Proxy 指定下载代理；按固定来源拉代码、下载权重并核验、构建独立Python虚拟环境容器。当前机器已安装，不需要重复下载。

没有安装到Codex全局，也没有改动其他MCP配置。官方安装脚本的全局注册步骤不适用于“作为工作台专家/工具”的范围，因此只复用其环境依赖和任务实现。上游MCP握手及四项工具清单已验证。完整依赖快照见 deploy/ocr/requirements-verified.txt，源版本与模型哈希见 deploy/ocr/source-lock.json。

没有发布公网服务、小程序或App安装包，没有推送Git。小米代码及版面模型遵循上游Apache-2.0与第三方声明，保留在原始checkout中。

## 验证

- scripts/test-mall-polish-ui.cjs：宽屏/轮播/收藏/相关推荐/订单筛选及五种宽度。
- scripts/test-mall-ui.cjs：既有搜索→选规格→登录→购物车→下单→取消完整回归。
- scripts/test-ocr-api.py：真实中文表格、CSV/Markdown、字段、问答、取消、幂等与用户隔离。
- scripts/test-ocr-pdf.py：真实PDF首N页边界、页数提示与中文正文。
- scripts/test-ocr-ui.cjs：页面上传、进度、表格预览、下载、原图核对、刷新保留。
- scripts/test-ocr-boundaries.py：租户/用户/套餐权限、私有worker鉴权和不公开监听。
- worker tests/test_domain.py：输入验证、合并表格、多表保留、CSV公式保护等八项。
- scripts/test-ocr-preview-security.cjs：不可信识别文本的脚本、外链、图片和样式均被阻止，表格正常保留。
- WorkOcrExcelExporterTest / WorkOcrExcelServiceTest：跨行跨列合并、多表、数值格式、编号、公式注入、异常范围、下载身份隔离。
- scripts/test-ocr-excel-api.py：历史结果XLSX、正确文件格式/响应头、不重跑识别；--live验证带五处合并的真实OCR样例。
- scripts/test-ocr-excel-ui.cjs：浏览器Excel下载、合并预览、原CSV回归、下载错误处理。本轮真实样例的A1:A2、B1:C1、D1:E1、A3:A4、A5:D5五处合并均已在XLSX中保留。
- scripts/test-ocr-chat.py：原生专家实际调用本地OCR状态，记录工具审计并返回工作区入口。
- 既有64项只读业务回归、后端全模块编译、PC类型检查/构建、商城构建。

证据保存在.runtime/ocr-*.json、.runtime/mall-polish-*.png与.runtime/logs/。不提交真实文档、密码或模型二进制。
