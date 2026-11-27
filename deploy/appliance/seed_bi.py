"""Initialize two editable datasets and three charts; never replace user edits."""
import os,json
from urllib.parse import quote_plus
from superset.app import create_app
from superset import db

with create_app().app_context():
    from superset.models.core import Database
    from superset.connectors.sqla.models import SqlaTable
    from superset.models.slice import Slice
    from superset.models.dashboard import Dashboard
    database=db.session.query(Database).filter_by(database_name='Work 项目分析库').one_or_none()
    if database is None:
        database=Database(database_name='Work 项目分析库',sqlalchemy_uri='mysql+pymysql://project_analyst:'+quote_plus(os.environ['WORK_PROJECT_DB_READ'])+'@project-db/work_projects?charset=utf8mb4',expose_in_sqllab=True,allow_dml=False,allow_ctas=False,allow_cvas=False)
        db.session.add(database);db.session.commit()
    tables={}
    for name in ['project_ledger','survey_summary']:
        table=db.session.query(SqlaTable).filter_by(database_id=database.id,table_name=name).one_or_none()
        if table is None:
            table=SqlaTable(table_name=name,database=database,schema='work_projects');db.session.add(table);db.session.commit();table.fetch_metadata();db.session.commit()
        tables[name]=table
        labels={'name':'名称','responses':'收集份数','published_version':'发布版本','synced_at':'同步时间','department':'负责部门','budget':'预算金额','spent':'执行金额','status':'项目状态','application_name':'所属应用'}
        for column in table.columns:
            if column.column_name in labels and not column.verbose_name:column.verbose_name=labels[column.column_name]
        db.session.commit()
    charts=[]
    definitions=[('项目预算与执行','project_ledger','echarts_timeseries_bar',{'x_axis':'department','metrics':[{'expressionType':'SQL','sqlExpression':'SUM(budget)','label':'预算'},{'expressionType':'SQL','sqlExpression':'SUM(spent)','label':'执行'}],'groupby':[],'orientation':'vertical','show_legend':True}),('项目状态分布','project_ledger','pie',{'groupby':['status'],'metric':'count','show_labels':True,'show_legend':True}),('问卷收集统计','survey_summary','table',{'all_columns':['name','responses','published_version','synced_at'],'query_mode':'raw','row_limit':100})]
    for title,table_name,kind,extra in definitions:
        table=tables[table_name];chart=db.session.query(Slice).filter_by(slice_name=title).one_or_none()
        if chart is None:
            chart=Slice(slice_name=title,viz_type=kind,datasource_id=table.id,datasource_type='table',params=json.dumps({'datasource':str(table.id)+'__table','viz_type':kind,'row_limit':1000,'time_range':'No filter','adhoc_filters':[],**extra},ensure_ascii=False))
            db.session.add(chart);db.session.commit()
        charts.append(chart)
    dashboard=db.session.query(Dashboard).filter_by(slug='work-project-analysis').one_or_none()
    if dashboard is None:
        layout={'DASHBOARD_VERSION_KEY':'v2','ROOT_ID':{'id':'ROOT_ID','type':'ROOT','children':['GRID_ID']},'GRID_ID':{'id':'GRID_ID','type':'GRID','children':['ROW-1','ROW-2'],'parents':['ROOT_ID']},'HEADER_ID':{'id':'HEADER_ID','type':'HEADER','meta':{'text':'项目与调研分析（本地演示）'}},'ROW-1':{'id':'ROW-1','type':'ROW','children':['CHART-1','CHART-2'],'parents':['ROOT_ID','GRID_ID'],'meta':{'background':'BACKGROUND_TRANSPARENT'}},'ROW-2':{'id':'ROW-2','type':'ROW','children':['CHART-3'],'parents':['ROOT_ID','GRID_ID'],'meta':{'background':'BACKGROUND_TRANSPARENT'}}}
        for index,chart in enumerate(charts,1):
            row='ROW-1' if index<3 else 'ROW-2';layout['CHART-'+str(index)]={'id':'CHART-'+str(index),'type':'CHART','children':[],'parents':['ROOT_ID','GRID_ID',row],'meta':{'chartId':chart.id,'sliceName':chart.slice_name,'width':6 if index<3 else 12,'height':50}}
        dashboard=Dashboard(dashboard_title='项目与调研分析（本地演示）',slug='work-project-analysis',published=True,slices=charts,position_json=json.dumps(layout),json_metadata=json.dumps({'refresh_frequency':30,'color_scheme':'supersetColors'}));db.session.add(dashboard);db.session.commit()
    print(json.dumps({'dashboardId':dashboard.id,'datasets':[x.id for x in tables.values()],'charts':[x.id for x in charts]}))
