from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
def edit(path,old,new):
 p=BASE/path;s=p.read_text('utf8');assert old in s,(path,old[:90]);p.write_text(s.replace(old,new),'utf8')
p=ROOT/'deploy/migration-policy.json';v=json.loads(p.read_text('utf8'));next(x for x in v.values() if isinstance(x,dict) and '94-workspace-composition.sql' in x)['95-work-application-center.sql']='common';p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
edit(Path('appliance/WorkPortalAccess.java'),'@Resource ObjectMapper json;','''@Resource ObjectMapper json;
 @Resource cn.iocoder.yudao.module.system.service.tenant.TenantService tenants;
 @Resource cn.iocoder.yudao.server.work.WorkModuleCatalog modules;
 public void validate(){tenants.validTenant(scope.tenant());if(!modules.opened(scope.tenant(),"workspace")||jdbc.queryForObject("SELECT COUNT(*) FROM system_users WHERE tenant_id=? AND id=? AND status=0 AND deleted=0",Integer.class,scope.tenant(),scope.user())!=1)throw new AccessDeniedException("账号或应用中心已停用");}''')
edit(Path('appliance/WorkPortalAccess.java'),'public Map<String,Object> entry(String id){var rows=','public Map<String,Object> entry(String id){validate();var rows=')
edit(Path('appliance/WorkPortalAccess.java'),'public Rights rights(Map<String,Object> e){','public Rights rights(Map<String,Object> e){validate();')
edit(Path('forms/WorkFormService.java'),'if(!existing.isEmpty()){if(!existing.get(0).get("input_hash").equals(digest))','''if(!existing.isEmpty()){var submitters=jdbc.queryForList("SELECT user_id FROM work_form_submitter WHERE submission_id=? AND tenant_id=?",existing.get(0).get("id"),tenant);if(!submitters.isEmpty()&&(!portal.realFormActor(id)||((Number)submitters.get(0).get("user_id")).longValue()!=scope.user())||submitters.isEmpty()&&portal.realFormActor(id))throw new AccessDeniedException("提交记录不属于当前账号");if(!existing.get(0).get("input_hash").equals(digest))''')
edit(Path('forms/WorkFormService.java'),'if(actor!=null&&(!portal.realFormActor(id)||!actor.equals(String.valueOf(scope.user()))))','if(portal.realFormActor(id)&&actor==null||actor!=null&&(!portal.realFormActor(id)||!actor.equals(String.valueOf(scope.user()))))')
edit(Path('appliance/WorkCompositionFlows.java'),'(a.ownRows()?" AND r.owner_id="+s.scope.user():"")','acl.portal.rowSql(a.rowScope(),"r.owner_id")')
edit(Path('appliance/WorkCompositionFlows.java'),'if(a.ownRows()&&user.asLong()!=actor)','if(s.jdbc.queryForObject("SELECT COUNT(*) FROM system_users WHERE tenant_id=? AND id=?"+acl.portal.rowSql(a.rowScope(),"id"),Integer.class,s.scope.tenant(),actor)!=1)')
edit(Path('appliance/WorkApplicationService.java'),'if(!rows.isEmpty()){var n=new LinkedHashMap<>(rows.get(0));','''if(!rows.isEmpty()){var first=rows.get(0);try{var a=acl.require(first.get("app_id").toString(),"read");if(s.jdbc.queryForObject("SELECT COUNT(*) FROM work_workspace_row WHERE tenant_id=? AND id=?"+acl.rowSql(a),Integer.class,s.scope.tenant(),first.get("id"))!=1)continue;}catch(AccessDeniedException denied){continue;}var n=new LinkedHashMap<>(first);''')
edit(Path('appliance/WorkApplicationService.java'),'var r=rows.get(0);lock(r.get("app_id").toString());if(approve)','''var r=rows.get(0);var access=acl.require(r.get("app_id").toString(),"read");if(s.jdbc.queryForObject("SELECT COUNT(*) FROM work_workspace_row WHERE tenant_id=? AND id=?"+acl.rowSql(access),Integer.class,s.scope.tenant(),r.get("id"))!=1)throw new AccessDeniedException("待办数据权限已撤销");lock(r.get("app_id").toString());if(approve)''')
edit(Path('appliance/WorkPortalAi.java'),'public Map<String,Object> create(String entry,JsonNode input){','public Map<String,Object> create(String entry,JsonNode input){return s.tx.execute(tx->{s.jdbc.queryForMap("SELECT id FROM system_users WHERE tenant_id=? AND id=? FOR UPDATE",s.scope.tenant(),s.scope.user());return createLocked(entry,input);});}\n private Map<String,Object> createLocked(String entry,JsonNode input){')
edit(Path('appliance/WorkPortalAi.java'),'access.require(entry,"use");s.jdbc.update("UPDATE work_portal_ai_run SET state=','access.require(entry,"use");if(!binding.equals(s.parse(access.entry(entry).get("binding_json"))))throw new IllegalStateException("运行期间发布版本已变化，结果未交付");s.jdbc.update("UPDATE work_portal_ai_run SET state=')
edit(Path('appliance/WorkPortalService.java'),'public List<Map<String,Object>> list(boolean manage){','public List<Map<String,Object>> list(boolean manage){acl.validate();')
edit(Path('appliance/WorkPortalService.java'),'public Object options(){','public Object options(){acl.validate();if(!acl.admin()&&s.jdbc.queryForObject("SELECT COUNT(*) FROM work_portal_app WHERE tenant_id=? AND owner_id=?",Integer.class,s.scope.tenant(),s.scope.user())==0)throw new AccessDeniedException("仅应用所有者可选择授权成员");')
# Aggregated form summaries cannot be filtered by submitter: only grant ALL here.
(BASE/'appliance/WorkBiScope.java').write_text('''package cn.iocoder.yudao.server.work.appliance;
import jakarta.annotation.Resource;
import org.springframework.stereotype.Service;
import org.springframework.security.access.AccessDeniedException;
import java.util.*;
@Service
public class WorkBiScope {
 @Resource WorkWorkspaceService s; @Resource WorkWorkspaceAcl acl; @Resource WorkPortalAccess portal; @Resource WorkExecutionIdentity identities;
 public String encode(long tenant,long user){return identities.as(tenant,user,()->{
  var apps=new LinkedHashMap<String,String>();
  for(var row:s.jdbc.queryForList("SELECT id FROM work_workspace_app WHERE tenant_id=?",tenant))try{var a=acl.require(row.get("id").toString(),"read");apps.put(row.get("id").toString(),a.rowScope());}catch(AccessDeniedException ignored){}
  var forms=new ArrayList<String>();for(var row:s.jdbc.queryForList("SELECT id,owner_id FROM work_form_app WHERE tenant_id=?",tenant)){String id=row.get("id").toString();var entry=portal.resource("FORM",id);if(entry==null){if(portal.admin()||((Number)row.get("owner_id")).longValue()==user)forms.add(id);}else{var r=portal.rights(entry);if(r.data()&&r.range().equals("ALL"))forms.add(id);}}
  var departmentUsers=s.jdbc.queryForList("SELECT id FROM system_users WHERE tenant_id=? AND deleted=0 AND dept_id=(SELECT dept_id FROM system_users WHERE tenant_id=? AND id=? AND deleted=0)",Long.class,tenant,tenant,user);
  String value=s.encode(Map.of("tenant",tenant,"user",user,"apps",apps,"forms",forms,"admin",portal.admin(),"departmentUsers",departmentUsers));if(value.length()>24000)throw new IllegalStateException("分析授权条目过多");return Base64.getUrlEncoder().withoutPadding().encodeToString(value.getBytes(java.nio.charset.StandardCharsets.UTF_8));
 });}
}
''','utf8')
p=ROOT/'deploy/appliance/work_security.py';s=p.read_text('utf8').replace("('ALL','OWN')","('ALL','OWN','DEPT')");s=s.replace('    return value\n','''    if not isinstance(value.get('departmentUsers',[]),list) or any(type(v) is not int or v<=0 for v in value.get('departmentUsers',[])):raise ValueError('Invalid department scope')
    return value
''',1);s=s.replace("('' if mode=='ALL' else ' AND owner_id='+str(user))","('' if mode=='ALL' else ' AND owner_id IN ('+','.join(str(v) for v in s.get('departmentUsers',[]))+')' if mode=='DEPT' and s.get('departmentUsers') else ' AND 1=0' if mode=='DEPT' else ' AND owner_id='+str(user))");p.write_text(s,'utf8')
print('Portal live identity, replay, approval and BI boundaries updated')
