export const scenarios = [
  {id:'meeting',title:'会议出发时间算错',subtitle:'从错误的 09:20 修正到 08:40，并处理跨日边界',
    description:'10 点开会、路程 60 分钟、提前 20 分钟到场，旧代码却建议 09:20 出发。让研发专家找到问题并修复。',
    file:'calculation.mjs',testFile:'calculation.test.mjs',expectedTests:6,
    prompt:'修复会议出发时间计算：会议10:00、路程60分钟、会前缓冲20分钟，应在08:40出发。按 README 处理跨日和无效输入。只修改 calculation.mjs，运行 npm test，最后用中文说明修改点和测试结果。'},
  {id:'csv',title:'客户 CSV 导出异常',subtitle:'修复中文文件标识、逗号换行转义及公式前缀',
    description:'客户名称含逗号、备注含换行时导出错列；表格软件还可能将以 = 开头的文本当作公式。让专家修好导出。',
    file:'export.mjs',testFile:'export.test.mjs',expectedTests:6,
    prompt:'修复客户CSV导出异常，严格按README要求处理UTF-8 BOM、逗号、引号、换行、空值和公式前缀。只修改 export.mjs，运行 npm test，最后用中文说明修改点和测试结果。'}
]

export const customWorkspace = {
  id:'custom',title:'空白工作区',workspaceName:'空白工作区 · Node.js 小工具',
  subtitle:'填写自己的需求，由专家开发源码、测试和使用说明',
  description:'在新的独立工作区中编写无外部依赖的 Node.js 小工具，生成 app.mjs、app.test.mjs 和 USAGE.md。',
  file:'app.mjs',testFile:'app.test.mjs',expectedTests:0,custom:true,
  editableFiles:['app.mjs','app.test.mjs','USAGE.md'],
  example:{title:'客户跟进优先级小工具',
    description:'开发并导出客户跟进优先级函数 rankCustomers(customers)。输入客户数组，每项含 name、overdueDays、amount。name 为非空字符串，overdueDays 和 amount 为非负有限数值。优先按逾期天数从高到低排列，逾期天数相同则按金额从高到低排列。返回新数组，不修改原输入。字段缺失或类型不符时抛出明确异常，并提供中文使用说明。',
    acceptanceCriteria:'正常排序和并列情况正确；不修改输入数组；空数组返回空数组；无效字段抛错。请覆盖这些情况编写 node:test 测试并运行通过。'}
}
export const workspaces = [...scenarios.map(s=>({...s,workspaceName:s.id==='meeting'?'会议时间计算示例仓库':'客户 CSV 导出示例仓库',editableFiles:[s.file],custom:false})),customWorkspace]
