SET NAMES utf8mb4;
-- Pipe industry extension: native ERP/HRM/MES own the master data. No demo records or grants.
CREATE TABLE work_pipe_command (
 tenant_id BIGINT NOT NULL, command_type VARCHAR(40) NOT NULL, request_key VARCHAR(80) NOT NULL, request_hash CHAR(64) NOT NULL,
 result_id VARCHAR(80) NOT NULL, created_by BIGINT NOT NULL, PRIMARY KEY(tenant_id,command_type,request_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_team (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, name VARCHAR(100) NOT NULL, leader_user_id BIGINT NOT NULL,
 enabled BOOLEAN NOT NULL DEFAULT TRUE, revision INT NOT NULL DEFAULT 1, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_team(tenant_id,id), UNIQUE KEY uk_pipe_team_name(tenant_id,name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_member (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, team_id CHAR(36) NOT NULL, employee_id BIGINT NOT NULL,
 valid_from DATE NOT NULL, valid_to DATE NULL, weight DECIMAL(20,6) NOT NULL,
 PRIMARY KEY(id), KEY idx_pipe_member(tenant_id,team_id,valid_from,valid_to),
 CONSTRAINT fk_pipe_member_team FOREIGN KEY(tenant_id,team_id) REFERENCES work_pipe_team(tenant_id,id),
 CHECK(weight>0), CHECK(valid_to IS NULL OR valid_to>=valid_from)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_product (
 tenant_id BIGINT NOT NULL, product_id BIGINT NOT NULL, supply_mode VARCHAR(12) NOT NULL,
 external_code VARCHAR(100) NOT NULL, specification VARCHAR(200) NOT NULL DEFAULT '', revision INT NOT NULL DEFAULT 1,
 PRIMARY KEY(tenant_id,product_id), UNIQUE KEY uk_pipe_external_product(tenant_id,external_code), CHECK(supply_mode IN ('SELF','BUY','MATERIAL','SPARE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_rate (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, product_id BIGINT NOT NULL, team_id CHAR(36) NOT NULL,
 valid_from DATE NOT NULL, valid_to DATE NULL, basis VARCHAR(12) NOT NULL, unit_price DECIMAL(20,6) NOT NULL,
 created_by BIGINT NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), KEY idx_pipe_rate(tenant_id,team_id,product_id,valid_from),
 CONSTRAINT fk_pipe_rate_team FOREIGN KEY(tenant_id,team_id) REFERENCES work_pipe_team(tenant_id,id),
 CHECK(basis IN ('QUALIFIED','TOTAL')), CHECK(unit_price>=0), CHECK(valid_to IS NULL OR valid_to>=valid_from)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_plan (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, order_item_id BIGINT NOT NULL, product_id BIGINT NOT NULL,
 machinery_id BIGINT NOT NULL, team_id CHAR(36) NOT NULL, quantity DECIMAL(20,6) NOT NULL,
 starts_at DATETIME NOT NULL, ends_at DATETIME NOT NULL, status VARCHAR(16) NOT NULL DEFAULT 'PLANNED',
 remark VARCHAR(1000) NOT NULL DEFAULT '', created_by BIGINT NOT NULL, revision INT NOT NULL DEFAULT 1,
 request_key VARCHAR(80) NOT NULL, request_hash CHAR(64) NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_plan(tenant_id,id), UNIQUE KEY uk_pipe_plan_request(tenant_id,request_key),
 KEY idx_pipe_plan_order(tenant_id,order_item_id), KEY idx_pipe_plan_machine(tenant_id,machinery_id,starts_at,ends_at),
 CONSTRAINT fk_pipe_plan_team FOREIGN KEY(tenant_id,team_id) REFERENCES work_pipe_team(tenant_id,id),
 CHECK(quantity>0), CHECK(ends_at>starts_at), CHECK(status IN ('PLANNED','ACTIVE','COMPLETED','CANCELLED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_report (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, plan_id CHAR(36) NOT NULL, report_date DATE NOT NULL,
 batch_no VARCHAR(100) NOT NULL, quantity DECIMAL(20,6) NOT NULL, qualified_qty DECIMAL(20,6) NULL, rejected_qty DECIMAL(20,6) NULL,
 status VARCHAR(16) NOT NULL DEFAULT 'SUBMITTED', reported_by BIGINT NOT NULL, inspected_by BIGINT NULL, accepted_by BIGINT NULL,
 inspected_at DATETIME NULL, accepted_at DATETIME NULL, reverse_reason VARCHAR(1000) NULL,
 piece_basis VARCHAR(12) NULL, unit_price DECIMAL(20,6) NULL, piece_amount DECIMAL(20,2) NULL,
 remark VARCHAR(1000) NOT NULL DEFAULT '', revision INT NOT NULL DEFAULT 1, request_key VARCHAR(80) NOT NULL, request_hash CHAR(64) NOT NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(id), UNIQUE KEY uk_pipe_report(tenant_id,id),
 UNIQUE KEY uk_pipe_report_request(tenant_id,request_key), UNIQUE KEY uk_pipe_report_batch(tenant_id,batch_no),
 KEY idx_pipe_report_date(tenant_id,report_date,status),
 CONSTRAINT fk_pipe_report_plan FOREIGN KEY(tenant_id,plan_id) REFERENCES work_pipe_plan(tenant_id,id),
 CHECK(quantity>0), CHECK(status IN ('SUBMITTED','INSPECTED','ACCEPTED','RETURNED','REVERSED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_report_worker (
 tenant_id BIGINT NOT NULL, report_id CHAR(36) NOT NULL, employee_id BIGINT NOT NULL, user_id BIGINT NULL,
 employee_name VARCHAR(100) NOT NULL, weight DECIMAL(20,6) NOT NULL, amount DECIMAL(20,2) NULL,
 PRIMARY KEY(tenant_id,report_id,employee_id), KEY idx_pipe_worker_user(tenant_id,user_id),
 CONSTRAINT fk_pipe_worker_report FOREIGN KEY(tenant_id,report_id) REFERENCES work_pipe_report(tenant_id,id), CHECK(weight>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_report_material (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, report_id CHAR(36) NOT NULL, product_id BIGINT NOT NULL, supplier_id BIGINT NOT NULL,
 supplier_batch VARCHAR(100) NOT NULL, quantity DECIMAL(20,6) NOT NULL, PRIMARY KEY(id),
 CONSTRAINT fk_pipe_material_report FOREIGN KEY(tenant_id,report_id) REFERENCES work_pipe_report(tenant_id,id), CHECK(quantity>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_inspection (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, report_id CHAR(36) NULL, purchase_line_id BIGINT NULL,
 supplier_batch VARCHAR(100) NOT NULL DEFAULT '', sample_qty DECIMAL(20,6) NOT NULL, sample_defect_qty DECIMAL(20,6) NOT NULL,
 result VARCHAR(12) NOT NULL, defect_note VARCHAR(2000) NOT NULL DEFAULT '', disposition VARCHAR(2000) NOT NULL DEFAULT '',
 inspector_id BIGINT NOT NULL, inspected_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_inspection(tenant_id,id),
 CONSTRAINT fk_pipe_inspection_report FOREIGN KEY(tenant_id,report_id) REFERENCES work_pipe_report(tenant_id,id),
 CHECK(sample_qty>0), CHECK(sample_defect_qty>=0 AND sample_defect_qty<=sample_qty),
 CHECK(result IN ('PASS','FAIL')), CHECK((report_id IS NULL) <> (purchase_line_id IS NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_dispatch (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, order_item_id BIGINT NOT NULL, report_id CHAR(36) NOT NULL,
 quantity DECIMAL(20,6) NOT NULL, dispatched_at DATETIME NOT NULL, remark VARCHAR(1000) NOT NULL DEFAULT '',
 created_by BIGINT NOT NULL, request_key VARCHAR(80) NOT NULL, request_hash CHAR(64) NOT NULL,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_dispatch_request(tenant_id,request_key),
 CONSTRAINT fk_pipe_dispatch_report FOREIGN KEY(tenant_id,report_id) REFERENCES work_pipe_report(tenant_id,id), CHECK(quantity>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_exchange (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, source_type VARCHAR(30) NOT NULL, source_id VARCHAR(80) NOT NULL,
 direction VARCHAR(8) NOT NULL, product_id BIGINT NOT NULL, batch_no VARCHAR(100) NOT NULL, quantity DECIMAL(20,6) NOT NULL,
 status VARCHAR(12) NOT NULL DEFAULT 'PENDING', external_no VARCHAR(100) NULL, error_message VARCHAR(1000) NULL,
 created_by BIGINT NOT NULL, confirmed_by BIGINT NULL, confirmed_at DATETIME NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_exchange_source(tenant_id,source_type,source_id),
 KEY idx_pipe_exchange_status(tenant_id,status,created_at), CHECK(direction IN ('IN','OUT')), CHECK(quantity>0),
 CHECK(status IN ('PENDING','EXPORTED','CONFIRMED','FAILED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_payrun (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, period CHAR(7) NOT NULL, status VARCHAR(12) NOT NULL DEFAULT 'DRAFT',
 revision INT NOT NULL DEFAULT 1, created_by BIGINT NOT NULL, confirmed_by BIGINT NULL, confirmed_at DATETIME NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(id), UNIQUE KEY uk_pipe_payrun(tenant_id,id),
 UNIQUE KEY uk_pipe_payrun_period(tenant_id,period), CHECK(status IN ('DRAFT','CONFIRMED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_payrun_line (
 tenant_id BIGINT NOT NULL, payrun_id CHAR(36) NOT NULL, employee_id BIGINT NOT NULL, user_id BIGINT NULL,
 employee_name VARCHAR(100) NOT NULL, job_number VARCHAR(100) NOT NULL, piece_pay DECIMAL(20,2) NOT NULL,
 base_pay DECIMAL(20,2) NOT NULL DEFAULT 0, attendance_deduction DECIMAL(20,2) NOT NULL DEFAULT 0,
 adjustment DECIMAL(20,2) NOT NULL DEFAULT 0, adjustment_reason VARCHAR(1000) NOT NULL DEFAULT '',
 total_pay DECIMAL(20,2) NOT NULL, PRIMARY KEY(tenant_id,payrun_id,employee_id),
 CONSTRAINT fk_pipe_payline_run FOREIGN KEY(tenant_id,payrun_id) REFERENCES work_pipe_payrun(tenant_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_payrun_source (
 tenant_id BIGINT NOT NULL, payrun_id CHAR(36) NOT NULL, report_id CHAR(36) NOT NULL, PRIMARY KEY(tenant_id,report_id),
 CONSTRAINT fk_pipe_paysource_run FOREIGN KEY(tenant_id,payrun_id) REFERENCES work_pipe_payrun(tenant_id,id),
 CONSTRAINT fk_pipe_paysource_report FOREIGN KEY(tenant_id,report_id) REFERENCES work_pipe_report(tenant_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_course (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, title VARCHAR(200) NOT NULL, version VARCHAR(40) NOT NULL,
 content TEXT NOT NULL, questions JSON NOT NULL, pass_score INT NOT NULL, status VARCHAR(12) NOT NULL DEFAULT 'DRAFT',
 created_by BIGINT NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_course(tenant_id,id), UNIQUE KEY uk_pipe_course_version(tenant_id,title,version),
 CHECK(pass_score BETWEEN 1 AND 100), CHECK(status IN ('DRAFT','PUBLISHED','ARCHIVED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_course_assignment (
 tenant_id BIGINT NOT NULL, course_id CHAR(36) NOT NULL, employee_id BIGINT NOT NULL, due_date DATE NOT NULL,
 assigned_by BIGINT NOT NULL, started_at DATETIME NULL, learned_at DATETIME NULL,
 PRIMARY KEY(tenant_id,course_id,employee_id),
 CONSTRAINT fk_pipe_assignment_course FOREIGN KEY(tenant_id,course_id) REFERENCES work_pipe_course(tenant_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_exam_attempt (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, course_id CHAR(36) NOT NULL, employee_id BIGINT NOT NULL, user_id BIGINT NOT NULL,
 answers JSON NOT NULL, score INT NOT NULL, passed BOOLEAN NOT NULL, request_key VARCHAR(80) NOT NULL,
 submitted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(id),
 UNIQUE KEY uk_pipe_exam_request(tenant_id,user_id,request_key),
 CONSTRAINT fk_pipe_attempt_course FOREIGN KEY(tenant_id,course_id) REFERENCES work_pipe_course(tenant_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_equipment_task (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, machinery_id BIGINT NOT NULL, task_type VARCHAR(12) NOT NULL,
 title VARCHAR(200) NOT NULL, assigned_user_id BIGINT NOT NULL, due_at DATETIME NOT NULL, repeat_days INT NOT NULL DEFAULT 0,
 status VARCHAR(12) NOT NULL DEFAULT 'OPEN', result VARCHAR(2000) NULL, completed_at DATETIME NULL, completed_by BIGINT NULL,
 revision INT NOT NULL DEFAULT 1, created_by BIGINT NOT NULL, PRIMARY KEY(id), UNIQUE KEY uk_pipe_task(tenant_id,id),
 KEY idx_pipe_task_due(tenant_id,assigned_user_id,status,due_at), CHECK(task_type IN ('INSPECT','MAINTAIN','REPAIR'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_equipment_reading (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, machinery_id BIGINT NOT NULL, reading_date DATE NOT NULL,
 energy_kwh DECIMAL(20,6) NOT NULL, running_hours DECIMAL(10,2) NOT NULL, remark VARCHAR(1000) NOT NULL DEFAULT '',
 created_by BIGINT NOT NULL, PRIMARY KEY(id), UNIQUE KEY uk_pipe_reading(tenant_id,machinery_id,reading_date),
 CHECK(energy_kwh>=0), CHECK(running_hours BETWEEN 0 AND 24)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_spare (
 tenant_id BIGINT NOT NULL, product_id BIGINT NOT NULL, minimum_qty DECIMAL(20,6) NOT NULL,
 confirmed_qty DECIMAL(20,6) NOT NULL DEFAULT 0, revision INT NOT NULL DEFAULT 1, PRIMARY KEY(tenant_id,product_id), CHECK(minimum_qty>=0), CHECK(confirmed_qty>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_spare_movement (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, product_id BIGINT NOT NULL, task_id CHAR(36) NULL, quantity DECIMAL(20,6) NOT NULL,
 reason VARCHAR(1000) NOT NULL, external_no VARCHAR(100) NOT NULL, created_by BIGINT NOT NULL,
 request_key VARCHAR(80) NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_spare_request(tenant_id,request_key), CHECK(quantity<>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_contract (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, supplier_id BIGINT NOT NULL, contract_no VARCHAR(100) NOT NULL,
 valid_from DATE NOT NULL, valid_to DATE NOT NULL, terms VARCHAR(2000) NOT NULL DEFAULT '',
 status VARCHAR(12) NOT NULL DEFAULT 'DRAFT', created_by BIGINT NOT NULL, approved_by BIGINT NULL, approved_at DATETIME NULL,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_contract(tenant_id,id), UNIQUE KEY uk_pipe_contract_no(tenant_id,contract_no),
 CHECK(valid_to>=valid_from), CHECK(status IN ('DRAFT','APPROVED','CLOSED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_contract_line (
 tenant_id BIGINT NOT NULL, contract_id CHAR(36) NOT NULL, product_id BIGINT NOT NULL, unit_price DECIMAL(20,6) NOT NULL, tax_percent DECIMAL(8,4) NOT NULL,
 PRIMARY KEY(tenant_id,contract_id,product_id),
 CONSTRAINT fk_pipe_contractline_contract FOREIGN KEY(tenant_id,contract_id) REFERENCES work_pipe_contract(tenant_id,id), CHECK(unit_price>=0), CHECK(tax_percent BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_purchase_link (
 tenant_id BIGINT NOT NULL, purchase_order_id BIGINT NOT NULL, contract_id CHAR(36) NOT NULL, freight DECIMAL(20,2) NOT NULL DEFAULT 0,
 PRIMARY KEY(tenant_id,purchase_order_id),
 CONSTRAINT fk_pipe_purchaselink_contract FOREIGN KEY(tenant_id,contract_id) REFERENCES work_pipe_contract(tenant_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_supply_event (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, purchase_order_id BIGINT NOT NULL, purchase_item_id BIGINT NULL, sale_item_id BIGINT NULL,
 event_type VARCHAR(12) NOT NULL, quantity DECIMAL(20,6) NOT NULL DEFAULT 0, amount DECIMAL(20,2) NOT NULL DEFAULT 0,
 reference_no VARCHAR(100) NOT NULL, supplier_batch VARCHAR(100) NOT NULL DEFAULT '', remark VARCHAR(1000) NOT NULL DEFAULT '',
 event_date DATE NOT NULL, created_by BIGINT NOT NULL, request_key VARCHAR(80) NOT NULL, request_hash CHAR(64) NOT NULL,
 PRIMARY KEY(id), UNIQUE KEY uk_pipe_supply_request(tenant_id,request_key),
 KEY idx_pipe_supply_order(tenant_id,purchase_order_id,event_type), CHECK(event_type IN ('SHIP','RECEIVE','PAYMENT','INVOICE','DELIVER'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_purchase_allocation (
 tenant_id BIGINT NOT NULL, purchase_item_id BIGINT NOT NULL, sale_item_id BIGINT NOT NULL, quantity DECIMAL(20,6) NOT NULL,
 PRIMARY KEY(tenant_id,purchase_item_id), KEY idx_pipe_purchase_sale(tenant_id,sale_item_id), CHECK(quantity>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_attachment (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, resource_type VARCHAR(24) NOT NULL, resource_id VARCHAR(80) NOT NULL,
 filename VARCHAR(200) NOT NULL, media_type VARCHAR(100) NOT NULL, content LONGBLOB NOT NULL, sha256 CHAR(64) NOT NULL,
 uploaded_by BIGINT NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(id),
 KEY idx_pipe_attachment_resource(tenant_id,resource_type,resource_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_audit (
 id BIGINT NOT NULL AUTO_INCREMENT, tenant_id BIGINT NOT NULL, user_id BIGINT NOT NULL, action VARCHAR(80) NOT NULL,
 resource_id VARCHAR(100) NOT NULL, detail JSON NOT NULL, created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 PRIMARY KEY(id), KEY idx_pipe_audit_resource(tenant_id,resource_id,id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_settings (
 tenant_id BIGINT NOT NULL, setting_key VARCHAR(60) NOT NULL, payload JSON NOT NULL, revision INT NOT NULL DEFAULT 1,
 updated_by BIGINT NOT NULL, updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(tenant_id,setting_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_wecom_binding (
 tenant_id BIGINT NOT NULL, user_id BIGINT NOT NULL, wecom_user_id VARCHAR(100) NOT NULL,
 PRIMARY KEY(tenant_id,user_id), UNIQUE KEY uk_pipe_wecom_user(tenant_id,wecom_user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_oauth_state (
 state_hash CHAR(64) NOT NULL, tenant_id BIGINT NOT NULL, verifier_hash CHAR(64) NOT NULL, expires_at DATETIME NOT NULL, consumed BOOLEAN NOT NULL DEFAULT FALSE,
 PRIMARY KEY(state_hash), KEY idx_pipe_oauth_expiry(expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE work_pipe_notice (
 id CHAR(36) NOT NULL, tenant_id BIGINT NOT NULL, user_id BIGINT NOT NULL, title VARCHAR(200) NOT NULL,
 resource_type VARCHAR(30) NOT NULL, resource_id VARCHAR(80) NOT NULL, read_at DATETIME NULL,
 delivery_status VARCHAR(16) NOT NULL DEFAULT 'PENDING', attempts INT NOT NULL DEFAULT 0, last_error VARCHAR(500) NULL,
 created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(id), KEY idx_pipe_notice_user(tenant_id,user_id,created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO system_menu(id,name,permission,type,sort,parent_id,path,icon,component,component_name,status,visible,keep_alive,always_show) VALUES
 (972000,'管材制造','',1,10,0,'pipe','ep:office-building','','',0,b'1',b'0',b'1'),
 (972001,'业务工作台','pipe:query',2,1,972000,'workbench','ep:data-board','pipe/workbench/index','PipeWorkbench',0,b'1',b'0',b'1'),
 (972002,'基础配置','pipe:settings',3,2,972001,'','','','',0,b'1',b'0',b'1'),
 (972003,'销售订单','pipe:order',3,3,972001,'','','','',0,b'1',b'0',b'1'),
 (972004,'生产排产','pipe:plan',3,4,972001,'','','','',0,b'1',b'0',b'1'),
 (972005,'车间报产','pipe:report',3,5,972001,'','','','',0,b'1',b'0',b'1'),
 (972006,'质量检验','pipe:quality',3,6,972001,'','','','',0,b'1',b'0',b'1'),
 (972007,'库管确认','pipe:warehouse',3,7,972001,'','','','',0,b'1',b'0',b'1'),
 (972008,'工资核算','pipe:payroll',3,8,972001,'','','','',0,b'1',b'0',b'1'),
 (972009,'培训管理','pipe:training',3,9,972001,'','','','',0,b'1',b'0',b'1'),
 (972010,'设备维保','pipe:equipment',3,10,972001,'','','','',0,b'1',b'0',b'1'),
 (972011,'采购办理','pipe:purchase',3,11,972001,'','','','',0,b'1',b'0',b'1'),
 (972012,'采购审核','pipe:purchase:approve',3,12,972001,'','','','',0,b'1',b'0',b'1'),
 (972013,'外部数据交换','pipe:integration',3,13,972001,'','','','',0,b'1',b'0',b'1'),
 (972014,'全企业业务范围','pipe:scope:all',3,14,972001,'','','','',0,b'1',b'0',b'1'),
 (972015,'车间手机工作台','pipe:query',2,2,972000,'mobile','ep:cellphone','pipe/mobile/index','PipeMobile',0,b'1',b'0',b'1');
