from superset.app import create_app
from superset import db
import json
app=create_app()
with app.app_context():
 from superset.models.core import Database
 from superset.connectors.sqla.models import SqlaTable
 from superset.models.slice import Slice
 from superset.models.dashboard import Dashboard
 database=db.session.query(Database).filter_by(database_name='Work 项目分析库').one()
 table=db.session.query(SqlaTable).filter_by(database_id=database.id,table_name='business_records').one_or_none()
 if table is None:
  table=SqlaTable(table_name='business_records',database=database,schema='work_projects');db.session.add(table);db.session.commit()
 # Synchronization may create the physical table after the dataset was registered.
 # Refresh existing metadata too; a nonempty partial schema is not sufficient.
 table.fetch_metadata()
 required={'application_name','entity_key','record_name','amount','workflow_state'}
 missing=required-{column.column_name for column in table.columns}
 if missing:raise RuntimeError('业务数据同步尚未完成，缺少字段：'+','.join(sorted(missing)))
 db.session.commit()
 for column in table.columns:
  column.verbose_name={'application_name':'业务应用','entity_key':'数据表','record_name':'业务事项','amount':'金额','workflow_state':'办理状态','created_at':'创建时间','synced_at':'同步时间','id':'记录编号'}.get(column.column_name,column.verbose_name)
 charts=[]
 for title,kind,extra in [('业务费用审批分布','pie',{'groupby':['workflow_state'],'metric':'count','show_labels':True}),('业务记录明细','table',{'query_mode':'raw','all_columns':['application_name','entity_key','record_name','amount','workflow_state'],'row_limit':100})]:
  chart=db.session.query(Slice).filter_by(slice_name=title).one_or_none()
  if chart is None:
   chart=Slice(slice_name=title,viz_type=kind,datasource_id=table.id,datasource_type='table',params=json.dumps({'datasource':str(table.id)+'__table','viz_type':kind,'time_range':'No filter','adhoc_filters':[],**extra},ensure_ascii=False));db.session.add(chart);db.session.commit()
  charts.append(chart)
 dashboard=db.session.query(Dashboard).filter_by(slug='work-business-analysis').one_or_none()
 if dashboard is None:
  layout={'DASHBOARD_VERSION_KEY':'v2','ROOT_ID':{'id':'ROOT_ID','type':'ROOT','children':['GRID_ID']},'GRID_ID':{'id':'GRID_ID','type':'GRID','children':['ROW-1'],'parents':['ROOT_ID']},'HEADER_ID':{'id':'HEADER_ID','type':'HEADER','meta':{'text':'业务应用与费用分析'}},'ROW-1':{'id':'ROW-1','type':'ROW','children':['CHART-1','CHART-2'],'parents':['ROOT_ID','GRID_ID'],'meta':{'background':'BACKGROUND_TRANSPARENT'}}}
  for i,chart in enumerate(charts,1):layout['CHART-'+str(i)]={'id':'CHART-'+str(i),'type':'CHART','children':[],'parents':['ROOT_ID','GRID_ID','ROW-1'],'meta':{'chartId':chart.id,'sliceName':chart.slice_name,'width':6,'height':60}}
  dashboard=Dashboard(dashboard_title='业务应用与费用分析',slug='work-business-analysis',published=True,slices=charts,position_json=json.dumps(layout));db.session.add(dashboard)
 db.session.commit();print('Business application analysis ready')
