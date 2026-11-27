import subprocess
from work_api import ROOT
sql="""CREATE TABLE IF NOT EXISTS work_development.training_evidence (id VARCHAR(40) PRIMARY KEY,tenant_id BIGINT NOT NULL,owner_id BIGINT NOT NULL,employee_no VARCHAR(40),course VARCHAR(120),hours DECIMAL(8,2),certificate VARCHAR(80));
INSERT IGNORE INTO work_development.training_evidence VALUES ('TRAIN-DEMO-001',1,1,'EMP001','岗位专业培训（演示）',32,'有效'),('TRAIN-DEMO-002',1,249,'EMP002','岗位专业培训（演示）',12,'待补充');"""
subprocess.run(['docker','exec','-i','work-appliance-project-db-1','sh','-c','MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4'],input=sql.encode(),check=True,capture_output=True);print('Fictional training evidence table prepared in development database')
