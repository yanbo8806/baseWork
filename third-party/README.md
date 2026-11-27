# 第三方代码与资源声明

baseWork 是多个开源组件与 Work 业务扩展的集成工程。公开仓库保留来源与组件各自的许可，不把整个工程或所有依赖重新标记为 MIT。

## 基础工程

五个基础上游的 URL 和固定提交见 `../upstream-lock.json`；从这些提交读取的原始 LICENSE 原文位于 `licenses/`，分别为 backend、frontend、mobile、goview、mall。源码还原后，各工程自己的 LICENSE 也仍保留。当前完整 Work 差异以 `../public-source-lock.json` 为准。

## 扩展组件

- MaxKB：固定 v2.10.10-lts / `5290738e7fe8bea2ce42d7c173e8f04604af595d`，原始 GPLv3 文本位于 `../extensions/maxkb-demo/LICENSE`；修改的覆盖层、业务桥与统一登录实现随该目录提供。没有更改 X-Pack 授权检查。
- AMIS、CloudBeaver、Superset：保留 `../extensions/appliance-resources/licenses/` 下的原始 LICENSE、Superset NOTICE 及来源记录。amis-editor 的包级许可独立核对。
- DeepSeek Superagent 核心：`../extensions/harness-runner/vendor/superagent-core/LICENSE`、`sources.json` 与依赖快照记录了原始文件、固定提交和 SDK 版本。
- 三维园区：`../extensions/park/sources.json`、`vendor/smartpark/LICENSE` 与 `public/models/LICENSE.md` 保留 smartPark-3D 与 Kenney 模型的来源、修改及许可。
- Noto Sans SC：字体随 `../extensions/appliance-resources/fonts/OFL.txt` 一起提供；Regular 字体为记录过的派生实例。
- 视频：准备脚本及 `../deploy/video/NOTICE.md` 记录 Sintel 片段来源与署名，原始视频不提交到 Git。
- OCR、语音与模型：分别见 `../deploy/ocr/source-lock.json`、`../extensions/pipe-speech/NOTICE.md` 与 `../docs/model-lock.json`；模型权重不在公开 Git 仓库内。
- Python/npm/Java/镜像依赖：各自保留许可证，不因 Work 品牌适配而移除。完整清单见 `../docs/license-inventory.md`。

## 未纳入公开仓库的本地内容

`extensions/tourism-dashboard/` 是此前用户提供的本地大屏副本，原声明未指定总括代码许可证，并对两张用户地图、地理边界及衍生图像提出再分发条件。公开仓库不复制这部分代码或素材，完整目录继续保留在原开发机器；有明确权利后可单独配置这个可选模块。构建脚本在目录缺失时跳过它。

本地 `deliverables/`、`.runtime/`、实际部署 `.env`、模型、数据备份及账号文件也不属于公开源码集合。

## 本项目原创部分

本次公开未另行替项目作者选择统一许可证。各来源已有许可继续适用；对于无单独许可声明的原创文件，使用与再分发条件需另与项目维护者确认。第三方软件许可证不覆盖其商标、外部服务账号或未授权数据。
