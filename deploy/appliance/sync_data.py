"""Read only the reviewed tenant-1 export views; publish a bounded analysis snapshot."""
import os, time, json, datetime
import pymysql

def synchronize():
    with pymysql.connect(host=os.environ.get("WORK_EXPORT_HOST","work-source"), user="work_workspace_export", password=os.environ["WORK_EXPORT_DB_PASSWORD"], database=os.environ.get("WORK_SOURCE_DB","work_workbench"), charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor) as source, pymysql.connect(host="project-db",user="project_developer",password=os.environ["WORK_PROJECT_DB_DEV"],database="work_projects",charset="utf8mb4",autocommit=False) as destination:
        with source.cursor() as read, destination.cursor() as write:
            write.execute("CREATE TABLE IF NOT EXISTS project_ledger (id CHAR(36) PRIMARY KEY,application_name VARCHAR(120),name VARCHAR(120),department VARCHAR(80),status VARCHAR(24),budget DECIMAL(18,2),spent DECIMAL(18,2),synced_at DATETIME NOT NULL)")
            write.execute("CREATE TABLE IF NOT EXISTS survey_summary (id CHAR(36) PRIMARY KEY,name VARCHAR(120),responses BIGINT,published_version INT,synced_at DATETIME NOT NULL)")
            for table in ['project_ledger']:
                write.execute("SHOW COLUMNS FROM "+table);columns={r[0] for r in write.fetchall()}
                for column,kind in [('tenant_id','BIGINT'),('app_id','CHAR(36)'),('owner_id','BIGINT')]:
                    if column not in columns:write.execute('ALTER TABLE '+table+' ADD COLUMN '+column+' '+kind)
            read.execute("SELECT * FROM work_export_project_ledger");projects=read.fetchall()
            read.execute("SELECT * FROM work_export_survey_summary");surveys=read.fetchall()
            stamp=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
            write.execute("CREATE TABLE IF NOT EXISTS business_records (id CHAR(36) PRIMARY KEY,application_name VARCHAR(120),entity_key VARCHAR(48),record_name VARCHAR(500),amount DECIMAL(18,2),workflow_state VARCHAR(16),created_at DATETIME,synced_at DATETIME NOT NULL)")
            write.execute('SHOW COLUMNS FROM business_records');columns={r[0] for r in write.fetchall()}
            for column,kind in [('tenant_id','BIGINT'),('app_id','CHAR(36)'),('owner_id','BIGINT')]:
                if column not in columns:write.execute('ALTER TABLE business_records ADD COLUMN '+column+' '+kind)
            read.execute("SELECT * FROM work_export_business_records");business=read.fetchall()
            write.execute("DELETE FROM business_records")
            for record in business:
                data=json.loads(record['data_json'])
                amount=data.get('amount',data.get('budget',0))
                label={'DRAFT':'草稿','PENDING':'审批中','APPROVED':'已通过','REJECTED':'已驳回','CANCELLED':'已取消'}.get(record['workflow_state'],record['workflow_state'])
                write.execute("INSERT INTO business_records(id,application_name,entity_key,record_name,amount,workflow_state,created_at,synced_at,tenant_id,app_id,owner_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(record['id'],record['application_name'],record['entity_key'],data.get('name',''),amount,label,record['created_at'],stamp,record['tenant_id'],record['app_id'],record['owner_id']))
            write.execute("DELETE FROM project_ledger")
            for p in projects:
                data=json.loads(p['data_json'])
                write.execute("INSERT INTO project_ledger(id,application_name,name,department,status,budget,spent,synced_at,tenant_id,app_id,owner_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",(p['id'],p['application_name'],data.get('name'),data.get('department'),data.get('status'),data.get('budget',0),data.get('spent',0),stamp,p['tenant_id'],p['app_id'],p['owner_id']))
            write.execute("DELETE FROM survey_summary")
            for s in surveys:write.execute("INSERT INTO survey_summary VALUES (%s,%s,%s,%s,%s)",(s['id'],s['name'],s['responses'],s['published_version'],stamp))
            from sync_composition import synchronize as sync_composition
            sync_composition(read,write,stamp)
            destination.commit()
    print(json.dumps({'status':'ok','projects':len(projects),'surveys':len(surveys),'at':stamp.isoformat()},ensure_ascii=False),flush=True)

if __name__=='__main__':
    while True:
        try:synchronize()
        except Exception as error:print(json.dumps({'status':'error','type':type(error).__name__}),flush=True)
        time.sleep(30)
