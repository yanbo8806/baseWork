"""Compile upstream Chinese catalogs and supply missing product/navigation translations."""
from pathlib import Path
import json
from babel.messages.pofile import read_po
from babel.messages.mofile import write_mo
folder=Path('/app/superset/translations/zh/LC_MESSAGES')
with (folder/'messages.po').open('rb') as stream:catalog=read_po(stream,locale='zh')
overrides={
 'Welcome':'工作空间','Home':'工作空间','Dashboards':'仪表盘','Dashboard':'仪表盘','Charts':'图表','Datasets':'数据集','Databases':'数据库',
 'SQL Lab':'SQL 分析','SQL':'SQL 分析','SQL Editor':'SQL 编辑器','Saved queries':'已保存查询','Query history':'查询历史','Settings':'设置',
 'Data':'数据','Create':'创建','Recent':'最近使用','Favorites':'收藏','Owned by me':'我创建的','Examples':'示例','Documentation':'使用文档',
 'About':'关于','Apache Superset':'Work 数据分析','Superset':'Work 数据分析','Add a chart':'新建图表','Add a dashboard':'新建仪表盘',
 'View all':'查看全部','No filter':'不限时间','Edit dashboard':'编辑仪表盘','Edit chart':'编辑图表','Explore':'探索分析',
 'Select a database':'选择数据库','Select a schema':'选择数据结构','Select a table':'选择数据表','Run':'执行','Save':'保存','Cancel':'取消',
 'Search':'搜索','Properties':'属性','Refresh':'刷新','Refresh dashboard':'刷新仪表盘','Untitled query':'未命名查询',
 'Welcome to Superset':'欢迎使用 Work 数据分析','Explore the data in this dataset':'探索此数据集','Database connections':'数据库连接',
 'Published':'已发布','Draft':'草稿','Not available':'暂无信息','Edit Dashboard':'编辑仪表盘','Settings':'设置','SQL':'SQL 分析',
 'Share':'分享','Download':'下载','Export to CSV':'导出 CSV','Export to Excel':'导出 Excel','View query':'查看查询',
 'Refresh chart':'刷新图表','Add chart':'添加图表','Save as':'另存为','Apply':'应用','Discard':'放弃修改',
 'Dimensions':'维度','Metrics':'指标','Filters':'筛选条件','Time range':'时间范围','Row limit':'行数限制','Results':'查询结果',
 'Create a new chart':'创建图表','Create a new dashboard':'创建仪表盘','Untitled Dashboard':'未命名仪表盘',
 'Charts and dashboards':'图表与仪表盘','Dashboard properties':'仪表盘属性','Edit properties':'编辑属性',
 'Chart Source':'图表数据源','View all charts':'查看全部图表','Update chart':'更新图表','Samples':'数据样本',
 'Drop columns here or click':'将字段拖放到此处或点击选择','Drop columns/metrics here or click':'将字段或指标拖放到此处或点击选择',
 'Showing %s of %s items':'显示 %s 项，共 %s 项','Added to %s dashboard':'已加入 %s 个仪表盘',
 'Added to %s dashboards':'已加入 %s 个仪表盘','%s rows':'%s 行','Last queried at: %s':'最近查询：%s',
 'Data error':'数据加载失败','Query':'查询','Customize':'样式设置','Sort by':'排序字段','Options':'选项',
 'Run query':'执行查询','Create chart':'创建图表','Dataset':'数据集','Chart':'图表','Untitled chart':'未命名图表',
 'Select ...':'请选择…','No results':'暂无结果','Save & go to dashboard':'保存并返回仪表盘',
 'Advanced analytics':'高级分析','Time comparison':'时间对比','Annotations and Layers':'注释与图层',
 'Columns':'字段','Group by':'分组字段','Data preview':'数据预览','Chart type':'图表类型',
 'Query mode':'查询模式','Aggregate':'汇总','Raw records':'原始记录','Server pagination':'服务端分页',
 'Last queried at':'最近查询时间','%s tab selected':'已选择 %s'
}
for key,value in overrides.items():
    message=catalog.get(key) or catalog.add(key,value)
    message.string=value
    message.flags.discard('fuzzy')
for key,value in [(('%s row','%s rows'),('%s 行',)),(('Added to 1 dashboard','Added to %s dashboards'),('已加入仪表盘',))]:
    message=catalog.get(key[0]) or catalog.add(key,value)
    message.string=value
    message.flags.discard('fuzzy')
with (folder/'messages.mo').open('wb') as stream:write_mo(stream,catalog)
messages={'':{'domain':'superset','lang':'zh','plural_forms':'nplurals=1; plural=0;'}}
for message in catalog:
    if not message.id or 'fuzzy' in message.flags:continue
    if isinstance(message.id,tuple):
        values=message.string if isinstance(message.string,tuple) else (message.string,)
        if any(values):messages[message.id[0]]=list(values)
    elif message.string:messages[message.id]=[message.string]
(folder/'messages.json').write_text(json.dumps({'domain':'superset','locale_data':{'superset':messages}},ensure_ascii=False),encoding='utf8')
print('Compiled Chinese UI catalog:',len(messages),'messages')
