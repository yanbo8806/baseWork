# 会议出发时间修复演示

只修改 calculation.mjs，保持导出 departureTime(meetingTime, travelMinutes, bufferMinutes)。输入会议时间为严格 HH:mm，两个分钟数必须是有限非负整数；支持 0–10080 分钟。输出 {dayOffset,time}，跨日前一天为 -1。

当前代码将提前到场缓冲加到了出发时间上，并且未处理跨日和错误输入。请修复并运行 npm test，不修改测试文件。所有时间为演示输入，不代表地图查询结果。
