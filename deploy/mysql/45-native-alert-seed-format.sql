-- Native list handlers store comma-separated values, while trigger/action objects are JSON.
UPDATE iot_alert_config SET scene_rule_ids=REPLACE(REPLACE(scene_rule_ids,'[',''),']',''),receive_user_ids='',receive_types=''
WHERE tenant_id=1 AND creator='1' AND description='演示告警，仅平台内记录' AND scene_rule_ids LIKE '[%';
