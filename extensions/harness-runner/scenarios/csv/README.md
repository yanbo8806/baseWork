# 客户 CSV 导出修复演示

只修改 export.mjs，保持导出 exportCustomers(rows)。返回 UTF-8 BOM 开头的 CSV，标题固定“客户名称,联系人,备注”，标题后 CRLF，记录之间使用 CRLF，无额外尾换行。

逗号、双引号、CR 或 LF 的单元格用双引号包裹，双引号翻倍。null/undefined 为空。=、+、-、@ 开头的单元格先加英文单引号，避免表格软件将它作为公式。非数组输入抛错。字段按 name、contact、note 排列。请运行 npm test，不修改测试文件。
