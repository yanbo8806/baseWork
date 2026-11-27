"""Full application fields and evaluation summaries remain in the protected analysis schema."""
import json
def synchronize(read,write,stamp):
    specs={
      'composition_records':('id CHAR(36) PRIMARY KEY,tenant_id BIGINT,app_id CHAR(36),owner_id BIGINT,entity_key VARCHAR(48),application_name VARCHAR(120),data_json JSON,workflow_state VARCHAR(24),updated_at DATETIME','work_export_composition_records'),
      'composition_checks':('id CHAR(36) PRIMARY KEY,tenant_id BIGINT,app_id CHAR(36),owner_id BIGINT,title VARCHAR(160),kind VARCHAR(20),state VARCHAR(24),result_json JSON,updated_at DATETIME','work_export_composition_checks'),
      'composition_flows':('id CHAR(36) PRIMARY KEY,tenant_id BIGINT,app_id CHAR(36),owner_id BIGINT,name VARCHAR(120),state VARCHAR(24),cursor_step INT,updated_at DATETIME','work_export_composition_flows'),
      'composition_datasets':('id CHAR(36) PRIMARY KEY,tenant_id BIGINT,app_id CHAR(36),name VARCHAR(120),definition_json JSON,source_json JSON,published_json JSON','work_export_composition_datasets')}
    for table,(definition,source) in specs.items():
      write.execute('CREATE TABLE IF NOT EXISTS '+table+' ('+definition+',synced_at DATETIME NOT NULL)')
      read.execute('SELECT * FROM '+source);rows=read.fetchall();write.execute('DELETE FROM '+table)
      for row in rows:write.execute('INSERT INTO '+table+' VALUES ('+','.join(['%s']*(len(row)+1))+')',tuple(row.values())+(stamp,))
