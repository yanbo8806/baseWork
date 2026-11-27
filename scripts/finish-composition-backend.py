from pathlib import Path
root=Path(__file__).resolve().parents[1]/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
p=root/'appliance/WorkDataSets.java';t=p.read_text('utf8');needle='Set<String> columns=new HashSet<>();';t=t.replace(needle,'if(input.path("publishBi").asBoolean()&&(!"WORKSPACE".equals(source.get("kind"))||!app.equals(s.parse(source.get("definition_json")).path("appId").asText())))throw new IllegalArgumentException("BI发布请选择当前应用业务表；其他来源可先映射导入");'+needle);p.write_text(t,'utf8')
p=root/'appliance/WorkCompositionFlows.java';t=p.read_text('utf8')
t=t.replace('for(var row:rows){row.put("taskId"','for(var row:rows){try{get(row.get("app_id").toString(),row.get("id").toString());}catch(AccessDeniedException denied){continue;}row.put("taskId"')
t=t.replace('acl.require(row.get("app_id").toString(),"read");if(input','get(row.get("app_id").toString(),row.get("id").toString());if(input')
t=t.replace('SET lease_until=NULL WHERE id=?','SET lease_until=NULL,updated_at=NOW() WHERE id=?')
t=t.replace('String id=UUID.randomUUID().toString();s.jdbc.update("INSERT INTO work_workspace_flow_run','String id=UUID.randomUUID().toString();try{s.jdbc.update("INSERT INTO work_workspace_flow_run')
t=t.replace('rows.get(0).get("definition_json"),"{}");event(id,0','rows.get(0).get("definition_json"),"{}");}catch(org.springframework.dao.DuplicateKeyException duplicate){return run(app,flow,input);}event(id,0')
# Retry failed report in place, keeping its original evidence and report id.
needle='ObjectNode request=step.deepCopy();request.put("flowRunId",id);'
t=t.replace(needle,'if(result.path("report").hasNonNull("id")){research.control(result.path("report").path("id").asText(),"RETRY");finish(id,cursor,result,"WAITING_REPORT","继续生成原报告");return;}'+needle)
t=t.replace('报告未完成，请先在资料报告中重试','报告未完成，可重试当前流程继续生成')
needle='acl.require(app,"read");}spec.putArray'
t=t.replace(needle,'long actor=s.scope.user();identities.as(s.scope.tenant(),user.asLong(),()->{var a=acl.require(app,"read");if(a.ownRows()&&user.asLong()!=actor)throw new AccessDeniedException("审批人无权查看发起人的数据，请调整成员范围");return null;});}spec.putArray')
t=t.replace('}catch(Exception ignored){/* No access => no ingestion. Revalidate next cycle; explicit runs show failures. */}', '}catch(Exception error){org.slf4j.LoggerFactory.getLogger(getClass()).warn("Composition trigger {} stopped: {}",f.get("id"),error.getClass().getSimpleName());}')
p.write_text(t,'utf8')
p=root/'appliance/WorkCollectionAttachments.java';t=p.read_text('utf8')
t=t.replace('var data=extractor.extract(file);','if(file.getSize()>8L*1024*1024)throw new IllegalArgumentException("单个附件最多8MB");var data=extractor.extract(file);')
t=t.replace('s.jdbc.queryForMap("SELECT id FROM work_form_app WHERE id=? FOR UPDATE",app);','var current=s.jdbc.queryForMap("SELECT is_published,published_version FROM work_form_app WHERE id=? AND tenant_id=? FOR UPDATE",app,tenant);if(!Objects.equals(current.get("published_version"),form.get("published_version"))||!Boolean.TRUE.equals(current.get("is_published"))&&!Integer.valueOf(1).equals(current.get("is_published")))throw new IllegalArgumentException("收集页已更新，请刷新");if(s.jdbc.queryForObject("SELECT COALESCE(SUM(OCTET_LENGTH(source_blob)),0) FROM work_form_attachment WHERE tenant_id=? AND app_id=?",Long.class,tenant,app)+file.getSize()>512L*1024*1024)throw new IllegalStateException("该收集应用附件已达512MB，请联系管理员归档");')
t=t.replace('public void attach(long tenant', '@org.springframework.scheduling.annotation.Scheduled(fixedDelay=3600000,initialDelay=60000) public void expirePending(){s.jdbc.update("DELETE FROM work_form_attachment WHERE submission_id IS NULL AND created_at<DATE_SUB(NOW(),INTERVAL 1 DAY)");}\n public void attach(long tenant'.replace('\\n','\n'))
p.write_text(t.replace(';}\n public void attach',';}'+chr(10)+' public void attach'),'utf8')
p=root/'forms/WorkFormService.java';t=p.read_text('utf8').replace('input.path("answers").toString()+input.path("attachments").toString()','input.path("answers").toString()+(input.path("attachments").isEmpty()?"":input.path("attachments").toString())');p.write_text(t,'utf8')
print('Composition backend hardened')
