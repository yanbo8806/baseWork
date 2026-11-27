from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
def edit(name,old,new):
 p=BASE/name;s=p.read_text('utf8');assert old in s,(name,old[:70]);p.write_text(s.replace(old,new),'utf8')
edit('appliance/WorkPortalAccess.java','public Rights rights(Map<String,Object> e){validate();','public Rights rights(Map<String,Object> e){return rights(e,false);}\n public String writeRange(Map<String,Object> e){return rights(e,true).range();}\n private Rights rights(Map<String,Object> e,boolean writing){validate();')
edit('appliance/WorkPortalAccess.java','if(u||d){String next=', 'if((u||d)&&(!writing||"WRITE".equals(g.get("use_mode")))){String next=')
edit('appliance/WorkWorkspaceAcl.java','a=new Access(app,role,r.range(),','a=new Access(app,role,operation.equals("write")?portal.writeRange(entry):r.range(),')
edit('forms/WorkFormService.java','if(entry!=null&&!portal.rights(entry).write())throw new AccessDeniedException("仅有查看权限");','if(entry!=null&&(!portal.rights(entry).write()||jdbc.queryForObject("SELECT COUNT(*) FROM work_form_submitter WHERE tenant_id=? AND submission_id=?"+portal.rowSql(portal.writeRange(entry),"user_id"),Integer.class,scope.tenant(),submission)!=1&&!portal.writeRange(entry).equals("ALL")))throw new AccessDeniedException("此记录不在可办理范围");')
edit('appliance/WorkApplicationService.java','private String syncState(', 'String syncState(')
edit('appliance/WorkPortalService.java','SELECT workflow_state FROM work_workspace_row WHERE id=? AND tenant_id=? AND owner_id=?','SELECT * FROM work_workspace_row WHERE id=? AND tenant_id=? AND owner_id=?')
edit('appliance/WorkPortalService.java','return rows.isEmpty()?"UNAVAILABLE":rows.get(0).get("workflow_state").toString();','return rows.isEmpty()?"UNAVAILABLE":business.syncState(rows.get(0));')
# Validate original publisher authority under delegated publication too.
edit('forms/WorkFormService.java','!permissions.hasAnyPermissions(publisher,"work:forms:publish")','!permissions.hasAnyPermissions(publisher,"work:forms:publish")&&portal.resource("FORM",app.get("id").toString())==null')
print('Write scopes and approval result refresh corrected')
