# 精细边框与动效知识（按需）

配方来自咸阳客响大屏的实际实现，不要求所有大屏用蓝青色或三栏布局。通用1.5视觉校准仍负责全图与分区闭环。

## 切角玻璃 KPI

入口：extensions/screen-kit/chrome.mjs 的 cutCornerPath()/softPolygon()；PC src/components/ScreenChrome/ScreenChrome.vue。技能内也附带 [无框架几何](../assets/screen-chrome.mjs) 与 [动效参数](../assets/screen-effects.mjs)，新组件可复制到受控源码，已有工程实现优先。随附 scripts/visual-effects.test.mjs 验证几何和参数，不代表视觉验收。

几何用实际局部像素，ResizeObserver重算切角；不把polygon后加border当成沿边描线，不用遮挡矩形拼角。内容保留DOM。

从后到前独立调：深色玻璃填充 → 弱外晕 → 1–1.5px连续切角边 → 裁剪后的宽内光 → 底部蓝色径向晕 → 横向白亮核心 → 可选路径流光。

水平SVG路径高度为0时，objectBoundingBox渐变可能消失。底部光条改 gradientUnits=userSpaceOnUse，以真实width设置x1/x2；外晕给足filter边界和容器overflow。不会因全页shadow变大而真正修好轮廓。

消防/地灾的SafetyPanel验证了同一陷阱也发生在filter：只有水平路径时，默认objectBoundingBox模糊区域高度为0。改filterUnits=userSpaceOnUse并给明确x/y/width/height，不能只调stdDeviation。共享SafetyPanel通过blue/green主题变量保持连续描边、内晕、标题线和底光独立。

本次实测问题：组件内部position:relative覆盖调用方单类absolute，导致右栏落到正常文档流。调用方布局用明确上下文选择器如 .telecom-stage > .screen-chrome，并测实际boundingClientRect，不只检查元素存在。

## 丝带/折角标题

ribbonPaths() 将面板外轮廓与短标题带分开；长底栏用headerWidth限定标题宽度，不能把小卡片横向拉成满屏绿带。亮边、折面、标题底线分别可调。

文字先匹配字体、字重、字号、字距和基线，再加弱阴影；不要依靠加粗/描白边弥补字体错误。

### 文字与装饰路径相交

消防与地灾共用SafetyHeader时，连接左右外框的SVG水平段穿过了副标题。不是CSS做不到，而是把参考图的边框错误连成跨文字的整条线，且整页检查漏掉了副标题。

先看原图文字所在条带，区分上/下边框与贯穿文字的多余线。对照实际DOM文字范围与SVG的屏幕坐标，特别注意不同主题的viewBox缩放、字号和基线。原图没有中间横线时，拆开左右描边子路径（用新的M起点），保留参考需要的底边和侧边；不要靠把文字往上移、提高z-index、加实色背景或加粗文字掩盖多余路径。

两种主题均做标题局部放大截图；等比缩放后再核对文字与描边的间距。项目scripts/test-safety-headers.cjs测量实际文字行盒和可见SVG描边交点，同时保留截图供人工复核；只匹配源码字符串或DOM存在不能验证此问题。局部通过只代表这个问题修复，不代替整页还原验收。

## 粒子、流光、光环、AI轨道

入口 extensions/screen-kit/effects.mjs。稳定目标ID有 background、kpi-olt、business-map、ai-core，DOM用data-effect-id。

低密度粒子用CSS transform/opacity；大量粒子或复杂轨迹评估Canvas/现有WebGL，不无条件安装新库。排布固定随机种子，仅用于装饰，不能生成业务指标。路径流光只改变高亮位置，保留业务节点与回调。

参数包含enabled、强度、速度/周期、数量等白名单；上限按设备和场景设置。配置按租户/账号/实例隔离，与业务数据分开。装饰pointer-events不拦点击，不遮标题数字。

关闭/隐藏/卸载需暂停并清理；尊重prefers-reduced-motion。window.__img2codeFreeze幂等冻结时间和动画、复位地图并等待字体/图表首帧；实时动画另测。不要随机重拍挑稳定帧。

## 聊天局部调整

“给OLT加慢速蓝光”只定位kpi-olt，读其现有配置和路径，改局部参数或层。保留位置/数据/标题/事件，回归其他区域。新效果优先配置，缺能力再增量扩展组件，不重写整屏。

验收目标局部同尺寸截图 + 放大切角/光条inspect + 全图回归 + 点击/暂停/resize。效果精致不能牺牲读数、连续轮廓与性能。

## 地图材质

艺术化参考可用数据驱动SVG/Three示意，节点、线路、标签独立编辑。纹理仅是材质；不能裁整块参考地图加热点。程序山脊不是DEM，艺术化坐标不是测绘。真实GIS需求按通用GIS配方与合法地理源实施。

售卖时分别确认品牌、用户素材和地图纹理授权；原用户提供图不能自动转授给所有客户。

现有FireScene为SVG艺术地图，GeologyScene使用Three.js矿坑/地形加SVG业务图层，坐标为场景百分比。不把投影/压缩按钮说成真实GIS，静态视频缩略图只能放在预览卡片内。程序矿坑需要台面与立面独立网格和法线，噪声高度图只能补形态，不能以粗网格阶梯冒充清晰矿坑。无真实现场模型时记录材质和形态残差。
