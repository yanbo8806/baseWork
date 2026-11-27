# MCP 服务来源

- 时间服务复用 Model Context Protocol 官方 Python SDK 1.26.0 与官方 mcp-server-time 2025.8.4，均为 MIT。这里只增加 Streamable HTTP 传输与内部鉴权。
- 上游：https://github.com/modelcontextprotocol/python-sdk 及 https://github.com/modelcontextprotocol/servers/tree/main/src/time 。
- 离线安装包在 vendor/；各包原始 LICENSE / NOTICE 随 wheel 保留并安装。dependencies.json 记录版本、SHA-256 和包内许可路径。
- 百度地图使用官方远程 MCP：https://mcp.map.baidu.com/mcp ，说明：https://github.com/baidu-maps/mcp 。未复制地图数据或提供商服务实现。
- 企查查使用智能体数据平台的工商、风险、经营三个官方远程 MCP，接入说明：https://agent.qcc.com/guide 。未复制提供商服务实现。
- 地图和企业信息数据的账号授权、配额及使用条款以对应服务提供商为准。提供商名称与图标不随企业品牌替换。
