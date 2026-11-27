from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work';WEB=ROOT/'app/yudao-ui-admin-vue3/src'
def edit(p,old,new):
 s=p.read_text('utf8');assert old in s,(p.name,old[:70]);p.write_text(s.replace(old,new),'utf8')
p=ROOT/'deploy/modules.json';v=json.loads(p.read_text('utf8'));m=next(m for m in v['modules'] if m['code']=='workspace');m['roots'].append(977000);m['apiPrefixes'].append('/work/portal/');m['description']='应用开发与发布、员工应用中心、数据库、自助分析与报告';m['note']='使用、设计、发布与数据管理分别授权';p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n','utf8')
edit(ROOT/'deploy/compose.maxkb.yaml','image: work-maxkb-demo:2026.11.25.6','image: work-maxkb-demo:2026.11.26.3')
for name in ['install-appliance.py','package-appliance-release.py']:
 edit(ROOT/'scripts'/name,'work-maxkb-demo:2026.11.25.6','work-maxkb-demo:2026.11.26.3')
edit(BASE/'appliance/WorkPortalService.java','public Object formSubmit(String id,JsonNode input,String ip){return','public Object formSubmit(String id,JsonNode input,String ip){if(!acl.require(id,"use").write())throw new AccessDeniedException("仅有查看权限，无法提交");return')
edit(BASE/'appliance/WorkPortalService.java','acl.require(entry,"data");if(!"FORM"','if(!acl.require(entry,"data").write())throw new AccessDeniedException("仅有查看权限，无法办理");if(!"FORM"')
edit(BASE/'appliance/WorkPortalAccess.java','if(!"FORM".equals(e.get("kind")))throw new IllegalArgumentException("不是收集应用");String before','if(!"FORM".equals(e.get("kind")))throw new IllegalArgumentException("不是收集应用");String before')
# Existing designer pages publish current releases; the distribution label reflects this policy.
edit(BASE/'appliance/WorkApplicationService.java','audit(app,id==null?', 'var entry=acl.portal.resource("BUSINESS",app);if(entry!=null&&id==null)acl.portal.request(entry.get("id").toString(),"BUSINESS",rowId,entry.get("name").toString());audit(app,id==null?')
edit(BASE/'appliance/WorkPortalService.java','if("BUSINESS".equals(e.get("kind"))){out.put("runtime"','if("BUSINESS".equals(e.get("kind"))){out.put("runtime"')
# Restrict source catalog to resources actually readable, including delegated form data managers.
p=BASE/'appliance/WorkDataSources.java';s=p.read_text('utf8');s=s.replace('for(JsonNode entity:s.parse(row.get("published_json"))','try{acl.require(row.get("id").toString(),"read");}catch(AccessDeniedException denied){continue;}for(JsonNode entity:s.parse(row.get("published_json"))')
a=s.index('List<Map<String,Object>> forms=List.of();');b=s.index('return Map.of("workspace"',a)
s=s[:a]+'''var choices=new ArrayList<>();if(modules.opened(s.scope.tenant(),"forms"))for(var row:s.jdbc.queryForList("SELECT id FROM work_form_app WHERE tenant_id=? AND is_published=1",s.scope.tenant()))try{var f=form(row.get("id").toString());choices.add(Map.of("id",f.get("id"),"name",f.get("name"),"fields",s.parse(f.get("published_json")).path("rules")));}catch(AccessDeniedException ignored){}'''+s[b:];p.write_text(s,'utf8')
# Publishing connectors includes a business application binding, never a fixed privileged identity.
p=WEB/'views/work/appliance/PortalPublish.vue';s=p.read_text('utf8');s=s.replace('<p class="hint">草稿修改','<el-form v-if="entry.kind===\'AI\'" label-position="top" class="mt-20px"><el-form-item label="关联业务应用（业务连接型智能体必选）"><el-select v-model="businessAppId" clearable placeholder="选择当前用户有权访问的业务应用"><el-option v-for="a in businessApps" :key="a.id" :value="a.id" :label="a.name"/></el-select></el-form-item></el-form><p class="hint">草稿修改')
s=s.replace("page=ref(''),busy=", "page=ref(''),businessAppId=ref(''),businessApps=ref<any[]>([]),busy=")
s=s.replace("page.value=entry.value.binding?.page", "businessAppId.value=entry.value.binding?.businessAppId||'';if(entry.value.kind==='AI')businessApps.value=await request.get({url:'/work/workspace/apps'});page.value=entry.value.binding?.page")
s=s.replace('page:page.value}}','page:page.value,businessAppId:businessAppId.value}}');p.write_text(s,'utf8')
print('Portal module, data handling and publication bindings finalized')
