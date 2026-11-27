from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
def edit(file,old,new):
 p=BASE/file;s=p.read_text('utf8');assert old in s,(file,old[:70]);p.write_text(s.replace(old,new),'utf8')
edit('appliance/WorkPortalController.java','") @ApiAccessLog(enable=false)','")')
p=BASE/'appliance/WorkPortalController.java';s=p.read_text('utf8').replace(' public CommonResult',' @ApiAccessLog(enable=false) public CommonResult');p.write_text(s,'utf8')
edit('appliance/WorkApplicationController.java',"@ss.hasPermission('work:workspace:query')","@ss.hasAnyPermissions('work:workspace:query','work:portal:use')")
edit('appliance/WorkApplicationService.java','out.put("rowScope",access.rowScope());','out.put("rowScope",access.rowScope());var portal=acl.portal.resource("BUSINESS",app);out.put("portalId",portal==null?"":portal.get("id"));')
edit('appliance/WorkWorkspaceService.java','public Object publish(String id,int revision){acl.require(id,"design");','public Object publish(String id,int revision){acl.require(id,"publish");')
edit('appliance/WorkPortalService.java','@Resource WorkCompositionFlows flows;','@Resource WorkExecutionIdentity identities; @Resource org.flowable.engine.HistoryService history;\n @Resource WorkCompositionFlows flows;')
edit('appliance/WorkPortalService.java','if(manage){v.put("binding",','if(manage){v.put("binding",')
edit('appliance/WorkPortalService.java','v.put("url","/t/"+s.scope.tenant()+"/apps/"+e.get("id"));','''v.put("url","/t/"+s.scope.tenant()+"/apps/"+e.get("id"));
 if(manage&&"FORM".equals(e.get("kind"))&&"ANONYMOUS".equals(e.get("access_mode")))v.put("anonymousUrl","/t/"+s.scope.tenant()+"/forms/"+s.jdbc.queryForObject("SELECT public_key FROM work_form_app WHERE tenant_id=? AND id=?",String.class,s.scope.tenant(),e.get("resource_id")));
 if(manage&&"BUSINESS".equals(e.get("kind")))v.put("pages",business.published(e.get("resource_id").toString()).path("pages"));''')
# Never throw while listing registered drafts that do not have a released model yet.
edit('appliance/WorkPortalService.java','if(manage&&"BUSINESS".equals(e.get("kind")))v.put("pages",business.published(e.get("resource_id").toString()).path("pages"));','if(manage&&"BUSINESS".equals(e.get("kind"))){try{v.put("pages",business.published(e.get("resource_id").toString()).path("pages"));}catch(IllegalStateException ignored){v.put("pages",List.of());}}')
edit('appliance/WorkPortalService.java','JsonNode model=business.published(resource);','JsonNode model=business.published(resource);preflightBusiness(resource,model);')
edit('appliance/WorkPortalService.java','else{JsonNode nativeApp=null;','else{if(!acl.admin())throw new AccessDeniedException("AI应用须由企业管理员审核知识库与工具访问范围后分发");JsonNode nativeApp=null;')
start=' private String requestState(Map<String,Object> req)'
p=BASE/'appliance/WorkPortalService.java';s=p.read_text('utf8');a=s.index(start);b=s.index(' public Object requestDetail',a)
s=s[:a]+''' private List<Map<String,Object>> requestFlows(Object submission){return s.jdbc.queryForList("SELECT r.id,r.state,r.cursor_step,r.result_json,r.error_message FROM work_workspace_flow_run r JOIN work_workspace_source d ON d.id=JSON_UNQUOTE(JSON_EXTRACT(r.definition_json,'$.steps[0].sourceId')) AND d.tenant_id=r.tenant_id AND d.app_id=r.app_id JOIN work_form_submitter u ON u.tenant_id=r.tenant_id AND u.submission_id=JSON_UNQUOTE(JSON_EXTRACT(r.input_json,'$.recordKey')) AND u.form_id=JSON_UNQUOTE(JSON_EXTRACT(d.definition_json,'$.formId')) WHERE r.tenant_id=? AND u.submission_id=? AND u.user_id=? AND d.kind='FORM' ORDER BY r.created_at DESC",s.scope.tenant(),submission,s.scope.user());}
 private String requestState(Map<String,Object> req){String kind=req.get("kind").toString(),id=req.get("resource_id").toString();
  if(kind.equals("AI")){var rows=s.jdbc.queryForList("SELECT state FROM work_portal_ai_run WHERE id=? AND tenant_id=? AND user_id=?",id,s.scope.tenant(),s.scope.user());return rows.isEmpty()?"UNAVAILABLE":rows.get(0).get("state").toString();}
  if(kind.equals("BUSINESS")){var rows=s.jdbc.queryForList("SELECT workflow_state FROM work_workspace_row WHERE id=? AND tenant_id=? AND owner_id=?",id,s.scope.tenant(),s.scope.user());return rows.isEmpty()?"UNAVAILABLE":rows.get(0).get("workflow_state").toString();}
  var flow=requestFlows(id);if(!flow.isEmpty())return flow.get(0).get("state").toString();
  var rows=s.jdbc.queryForList("SELECT process_instance_id,status FROM work_form_submission WHERE tenant_id=? AND id=?",s.scope.tenant(),id);if(rows.isEmpty())return "UNAVAILABLE";Object process=rows.get(0).get("process_instance_id");if(process!=null){var instance=history.createHistoricProcessInstanceQuery().processInstanceId(process.toString()).processInstanceTenantId(String.valueOf(s.scope.tenant())).includeProcessVariables().singleResult();if(instance!=null){Object status=instance.getProcessVariables().get("PROCESS_STATUS");if(status instanceof Number n)return switch(n.intValue()){case 2->"APPROVED";case 3->"REJECTED";case 4->"CANCELLED";default->"PROCESSING";};}}return rows.get(0).get("status").toString();
 }
 private void preflightBusiness(String resource,JsonNode model){for(JsonNode entity:model.path("entities"))if(entity.path("approval").path("enabled").asBoolean())for(JsonNode reviewer:entity.path("approval").path("approvers"))identities.as(s.scope.tenant(),reviewer.asLong(),()->{var a=businessAcl.require(resource,"read");if(!a.rowScope().equals("ALL"))throw new IllegalStateException("审批人须授权管理应用全部数据，避免跨部门申请无法处理");return null;});}
 public Object formHandle(String entry,String submission,JsonNode body){var e=acl.entry(entry);acl.require(entry,"data");if(!"FORM".equals(e.get("kind")))throw new IllegalArgumentException();return forms.handle(e.get("resource_id").toString(),submission,body);}
 public Object dataRuntime(String id){acl.require(id,"data");var e=acl.entry(id);var out=view(e,acl.rights(e),false);if("BUSINESS".equals(e.get("kind")))out.put("runtime",business.runtime(e.get("resource_id").toString()));return out;}
''' + s[b:]
old='var runs=s.jdbc.queryForList("SELECT id,state,cursor_step,result_json,error_message FROM work_workspace_flow_run WHERE tenant_id=? AND JSON_UNQUOTE(JSON_EXTRACT(input_json,\'$.recordKey\'))=? ORDER BY created_at DESC",s.scope.tenant(),req.get("resource_id"));';assert old in s;s=s.replace(old,'var runs=requestFlows(req.get("resource_id"));')
s=s.replace('if(kind.equals("BUSINESS")){var data=', 'if(kind.equals("BUSINESS")){if("UNAVAILABLE".equals(out.get("state")))return out;var data=')
p.write_text(s,'utf8')
edit('appliance/WorkPortalController.java',' @ExceptionHandler(IllegalArgumentException.class)',''' @GetMapping("/apps/{id}/data") @ApiAccessLog(enable=false) public CommonResult<?> dataRuntime(@PathVariable String id){return success(service.dataRuntime(id));}
 @PutMapping("/apps/{id}/submissions/{submission}") @ApiAccessLog(enable=false) public CommonResult<?> handle(@PathVariable String id,@PathVariable String submission,@RequestBody JsonNode body){return success(service.formHandle(id,submission,body));}
 @ExceptionHandler(IllegalArgumentException.class)''')
print('Portal service and authenticated business runtime updated')
