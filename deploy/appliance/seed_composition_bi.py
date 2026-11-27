"""Register published business models as native, editable BI datasets with full field selection."""
import json,re,os
import pymysql
from superset.app import create_app
from superset import db

with create_app().app_context():
 from superset.models.core import Database
 from superset.connectors.sqla.models import SqlaTable
 from superset.models.slice import Slice
 from superset.models.dashboard import Dashboard
 database=db.session.query(Database).filter_by(database_name='Work 项目分析库').one()
 for name in ['project_ledger','business_records','composition_records','composition_checks','composition_flows']:
  table=db.session.query(SqlaTable).filter_by(database_id=database.id,table_name=name).one_or_none()
  if table is None:table=SqlaTable(table_name=name,database=database,schema='work_projects');db.session.add(table);db.session.commit()
  table.fetch_metadata()
 db.session.commit()
 with pymysql.connect(host='project-db',user='project_analyst',password=os.environ['WORK_PROJECT_DB_READ'],database='work_projects',cursorclass=pymysql.cursors.DictCursor) as connection:
  with connection.cursor() as cursor:cursor.execute('SELECT * FROM composition_datasets');definitions=cursor.fetchall()
 charts=[]
 for item in definitions:
  definition=json.loads(item['definition_json']);source=json.loads(item['source_json']);model=json.loads(item['published_json']);entity=next((e for e in model['entities'] if e['key']==source.get('entity')),None)
  if not entity or not re.fullmatch(r'[a-f0-9-]{36}',item['app_id']) or not re.fullmatch(r'[a-z][a-z0-9_]{0,47}',entity['key']):continue
  projections=['id','tenant_id','app_id','owner_id','workflow_state','updated_at']
  for field in entity['fields']:
   key=field['key']
   if not re.fullmatch(r'[a-z][a-z0-9_]{0,47}',key):raise ValueError('Invalid field')
   expression="JSON_UNQUOTE(JSON_EXTRACT(data_json,'$."+key+"'))"
   if field['type']=='number':expression='CAST('+expression+' AS DECIMAL(24,6))'
   projections.append(expression+' AS '+chr(96)+key+chr(96))
  query="SELECT "+','.join(projections)+" FROM work_projects.composition_records WHERE app_id='"+item['app_id']+"' AND entity_key='"+entity['key']+"'"
  name='work_dataset_'+item['id'].replace('-','')
  table=db.session.query(SqlaTable).filter_by(database_id=database.id,table_name=name).one_or_none()
  if table is None:
   table=SqlaTable(table_name=name,database=database,schema='work_projects',sql=query);db.session.add(table);db.session.commit();table.fetch_metadata();table.description=item['name']+'；数据按Work当前账号权限过滤。';db.session.commit()
  if table.sql!=query:
   table.sql=query;table.fetch_metadata();db.session.commit()
  if not table.columns:table.fetch_metadata();db.session.commit()
  labels={f['key']:f['label'] for f in entity['fields']}
  for column in table.columns:
   if column.column_name in labels:column.verbose_name=labels[column.column_name]
  title=item['name']+' · 分布'
  chart=db.session.query(Slice).filter_by(slice_name=title).one_or_none()
  group=definition.get('groupBy','');metric={'expressionType':'SQL','sqlExpression':'SUM('+definition['sumField']+')','label':'合计'} if definition.get('sumField') else 'count'
  params={'datasource':str(table.id)+'__table','viz_type':'pie' if group else 'table','time_range':'No filter','adhoc_filters':[],'groupby':[group] if group else [],'metric':metric,'show_labels':True,'row_limit':100}
  if not group:params.update(query_mode='raw',all_columns=[f['key'] for f in entity['fields']])
  if chart is None:chart=Slice(slice_name=title,viz_type=params['viz_type'],datasource_id=table.id,datasource_type='table',params=json.dumps(params,ensure_ascii=False));db.session.add(chart);db.session.commit()
  charts.append(chart)
 for name,title,group in [('composition_checks','业务核对结果分布','state'),('composition_flows','组合流程运行状态','state')]:
  table=db.session.query(SqlaTable).filter_by(database_id=database.id,table_name=name).one();chart=db.session.query(Slice).filter_by(slice_name=title).one_or_none()
  if chart is None:chart=Slice(slice_name=title,viz_type='pie',datasource_id=table.id,datasource_type='table',params=json.dumps({'datasource':str(table.id)+'__table','viz_type':'pie','groupby':[group],'metric':'count','time_range':'No filter','adhoc_filters':[],'show_labels':True}));db.session.add(chart);db.session.commit()
  charts.append(chart)
 dashboard=db.session.query(Dashboard).filter_by(slug='work-composition-analysis').one_or_none()
 if dashboard is None:
  layout={'DASHBOARD_VERSION_KEY':'v2','ROOT_ID':{'id':'ROOT_ID','type':'ROOT','children':['GRID_ID']},'GRID_ID':{'id':'GRID_ID','type':'GRID','children':[],'parents':['ROOT_ID']},'HEADER_ID':{'id':'HEADER_ID','type':'HEADER','meta':{'text':'业务联动与职级晋升分析'}}}
  for index,chart in enumerate(charts):
   row='ROW-'+str(index//2);cid='CHART-'+str(chart.id)
   if row not in layout:layout['GRID_ID']['children'].append(row);layout[row]={'id':row,'type':'ROW','children':[],'parents':['ROOT_ID','GRID_ID'],'meta':{'background':'BACKGROUND_TRANSPARENT'}}
   layout[row]['children'].append(cid);layout[cid]={'id':cid,'type':'CHART','children':[],'parents':['ROOT_ID','GRID_ID',row],'meta':{'chartId':chart.id,'sliceName':chart.slice_name,'width':6,'height':50}}
  dashboard=Dashboard(dashboard_title='业务联动与职级晋升分析',slug='work-composition-analysis',published=True,slices=charts,position_json=json.dumps(layout));db.session.add(dashboard)
 if dashboard:
  # Append new published charts without changing existing placements/customizations.
  layout=json.loads(dashboard.position_json or '{}');grid=layout.get('GRID_ID')
  if grid:
   present={c.id for c in dashboard.slices}
   for chart in charts:
    if chart.id in present:continue
    row='WORK-ROW-'+str(chart.id);cid='CHART-'+str(chart.id)
    grid['children'].append(row)
    layout[row]={'id':row,'type':'ROW','children':[cid],'parents':['ROOT_ID','GRID_ID'],'meta':{'background':'BACKGROUND_TRANSPARENT'}}
    layout[cid]={'id':cid,'type':'CHART','children':[],'parents':['ROOT_ID','GRID_ID',row],'meta':{'chartId':chart.id,'sliceName':chart.slice_name,'width':6,'height':50}}
    dashboard.slices.append(chart)
   dashboard.position_json=json.dumps(layout)
 db.session.commit()
 print('Native composition BI ready; preserved existing charts and layouts')
