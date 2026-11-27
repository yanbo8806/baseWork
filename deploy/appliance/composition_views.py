"""Shared export definitions for platform and customer installations."""
def views(tenant,database):
    if not str(tenant).isdigit() or not database.replace('_','').isalnum():raise ValueError('Invalid deployment binding')
    tenant=int(tenant)
    definitions={
      'work_export_project_ledger':f'SELECT r.id,r.tenant_id,r.app_id,r.owner_id,a.name AS application_name,r.data_json FROM work_workspace_record r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id={tenant}',
      'work_export_survey_summary':f'SELECT a.id,a.name,a.published_version,(SELECT COUNT(*) FROM work_form_submission s WHERE s.app_id=a.id AND s.tenant_id=a.tenant_id) AS responses FROM work_form_app a WHERE a.tenant_id={tenant}',
      'work_export_business_records':f"SELECT r.id,r.tenant_id,r.app_id,r.owner_id,a.name AS application_name,r.entity_key,JSON_OBJECT('name',JSON_UNQUOTE(JSON_EXTRACT(r.data_json,'$.name')),'amount',COALESCE(JSON_EXTRACT(r.data_json,'$.amount'),JSON_EXTRACT(r.data_json,'$.budget'),0)) AS data_json,r.workflow_state,r.created_at FROM work_workspace_row r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id={tenant}",
      'work_export_composition_records':f'SELECT r.id,r.tenant_id,r.app_id,r.owner_id,r.entity_key,a.name AS application_name,r.data_json,r.workflow_state,r.updated_at FROM work_workspace_row r JOIN work_workspace_app a ON a.id=r.app_id AND a.tenant_id=r.tenant_id WHERE r.tenant_id={tenant}',
      'work_export_composition_checks':f'SELECT c.id,c.tenant_id,c.app_id,c.owner_id,c.title,c.kind,c.state,c.result_json,c.updated_at FROM work_workspace_check c WHERE c.tenant_id={tenant}',
      'work_export_composition_flows':f'SELECT r.id,r.tenant_id,r.app_id,r.owner_id,f.name,r.state,r.cursor_step,r.updated_at FROM work_workspace_flow_run r JOIN work_workspace_flow f ON f.id=r.flow_id AND f.tenant_id=r.tenant_id WHERE r.tenant_id={tenant}',
      'work_export_composition_datasets':f"SELECT d.id,d.tenant_id,d.app_id,d.name,d.definition_json,s.definition_json AS source_json,m.published_json FROM work_workspace_dataset d JOIN work_workspace_source s ON s.id=JSON_UNQUOTE(JSON_EXTRACT(d.definition_json,'$.sourceId')) AND s.tenant_id=d.tenant_id JOIN work_workspace_model m ON m.app_id=d.app_id AND m.tenant_id=d.tenant_id WHERE d.tenant_id={tenant} AND d.publish_bi=1 AND s.enabled=1 AND s.kind='WORKSPACE' AND JSON_UNQUOTE(JSON_EXTRACT(s.definition_json,'$.appId'))=d.app_id"
    }
    return '\n'.join('CREATE OR REPLACE SQL SECURITY DEFINER VIEW '+name+' AS '+query+'; GRANT SELECT ON '+database+'.'+name+" TO 'work_workspace_export'@'%';" for name,query in definitions.items())
