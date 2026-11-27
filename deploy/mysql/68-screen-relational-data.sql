SET NAMES utf8mb4;
-- Independent screen aggregates. No platform business tables or demonstration rows are read.
-- Stop screen writers before applying this migration and start the matching application afterwards.
ALTER TABLE work_screen_instance
  ADD UNIQUE KEY uk_screen_instance_scope (tenant_id,product,id);

CREATE TABLE work_screen_dataset (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  schema_code VARCHAR(80) NOT NULL,
  title VARCHAR(120) NOT NULL,
  subtitle VARCHAR(120) NOT NULL,
  data_label VARCHAR(120) NOT NULL,
  data_updated_at VARCHAR(50) NOT NULL,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (tenant_id,product,instance_id),
  CONSTRAINT fk_screen_dataset_instance FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_instance (tenant_id,product,id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏数据集元信息；保留业务时间及时区';

CREATE TABLE work_screen_metric (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  metric_key VARCHAR(60) NOT NULL,
  numeric_value DOUBLE NULL,
  PRIMARY KEY (tenant_id,product,instance_id,metric_key),
  KEY idx_screen_metric_key (tenant_id,product,metric_key),
  CONSTRAINT fk_screen_metric_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏统计指标；NULL表示未知，不等同零';

CREATE TABLE work_screen_chart_point (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  chart_key VARCHAR(60) NOT NULL,
  sort_order INT NOT NULL,
  point_label VARCHAR(120) NOT NULL,
  numeric_value DOUBLE NULL,
  PRIMARY KEY (tenant_id,product,instance_id,chart_key,sort_order),
  CONSTRAINT fk_screen_chart_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏趋势、分类占比等图表点；顺序独立于标签';

CREATE TABLE work_screen_list_item (
  tenant_id BIGINT NOT NULL,
  product VARCHAR(40) NOT NULL,
  instance_id CHAR(36) NOT NULL,
  list_key VARCHAR(60) NOT NULL,
  sort_order INT NOT NULL,
  item_text VARCHAR(120) NOT NULL,
  PRIMARY KEY (tenant_id,product,instance_id,list_key,sort_order),
  CONSTRAINT fk_screen_list_dataset FOREIGN KEY (tenant_id,product,instance_id)
    REFERENCES work_screen_dataset (tenant_id,product,instance_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='独立大屏有序展示列表；不引用平台客户记录';

-- Convert existing customer/demo snapshots without changing identity, publication, members or revision.
-- payload remains a compatibility mirror; the new application reads the relational tables above.
START TRANSACTION;
INSERT INTO work_screen_dataset (tenant_id,product,instance_id,schema_code,title,subtitle,data_label,data_updated_at)
SELECT tenant_id,product,id,
  JSON_UNQUOTE(JSON_EXTRACT(payload,'$.schema')),
  JSON_UNQUOTE(JSON_EXTRACT(payload,'$.meta.title')),
  JSON_UNQUOTE(JSON_EXTRACT(payload,'$.meta.subtitle')),
  JSON_UNQUOTE(JSON_EXTRACT(payload,'$.meta.dataLabel')),
  JSON_UNQUOTE(JSON_EXTRACT(payload,'$.meta.updatedAt'))
FROM work_screen_instance WHERE product='telecom-v1';

INSERT INTO work_screen_metric (tenant_id,product,instance_id,metric_key,numeric_value)
SELECT s.tenant_id,s.product,s.id,k.metric_key,
  CAST(NULLIF(JSON_UNQUOTE(JSON_EXTRACT(s.payload,CONCAT('$.metrics.',k.metric_key))),'null') AS DOUBLE)
FROM work_screen_instance s
JOIN JSON_TABLE(JSON_KEYS(s.payload,'$.metrics'),'$[*]' COLUMNS (metric_key VARCHAR(60) PATH '$')) k ON TRUE
WHERE s.product='telecom-v1';

INSERT INTO work_screen_chart_point (tenant_id,product,instance_id,chart_key,sort_order,point_label,numeric_value)
SELECT s.tenant_id,s.product,s.id,'qualityTrend',p.sort_order,p.point_label,p.numeric_value
FROM work_screen_instance s
JOIN JSON_TABLE(s.payload,'$.qualityTrend[*]' COLUMNS (
  sort_order FOR ORDINALITY, point_label VARCHAR(120) PATH '$.date' ERROR ON EMPTY ERROR ON ERROR,
  numeric_value DOUBLE PATH '$.value' NULL ON EMPTY ERROR ON ERROR
)) p ON TRUE WHERE s.product='telecom-v1';

INSERT INTO work_screen_chart_point (tenant_id,product,instance_id,chart_key,sort_order,point_label,numeric_value)
SELECT s.tenant_id,s.product,s.id,'issues',p.sort_order,p.point_label,p.numeric_value
FROM work_screen_instance s
JOIN JSON_TABLE(s.payload,'$.issues[*]' COLUMNS (
  sort_order FOR ORDINALITY, point_label VARCHAR(120) PATH '$.name' ERROR ON EMPTY ERROR ON ERROR,
  numeric_value DOUBLE PATH '$.value' NULL ON EMPTY ERROR ON ERROR
)) p ON TRUE WHERE s.product='telecom-v1';

INSERT INTO work_screen_list_item (tenant_id,product,instance_id,list_key,sort_order,item_text)
SELECT s.tenant_id,s.product,s.id,'vipCustomers',v.sort_order,v.item_text
FROM work_screen_instance s
JOIN JSON_TABLE(s.payload,'$.vipCustomers[*]' COLUMNS (
  sort_order FOR ORDINALITY, item_text VARCHAR(120) PATH '$' ERROR ON EMPTY ERROR ON ERROR
)) v ON TRUE WHERE s.product='telecom-v1';
COMMIT;
