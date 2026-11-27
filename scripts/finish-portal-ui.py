from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'app/yudao-ui-admin-vue3/src'
def edit(root,file,old,new):
 p=root/file;s=p.read_text('utf8');assert old in s,(file,old[:90]);p.write_text(s.replace(old,new),'utf8')
edit(WEB,'router/modules/remaining.ts',"const remainingRouter: AppRouteRecordRaw[] = [","""const remainingRouter: AppRouteRecordRaw[] = [
  {path:'/apps/:id',name:'WorkPortalRuntime',component:()=>import('@/views/work/appliance/PortalRuntime.vue'),meta:{title:'应用',hidden:true,canTo:true,noCache:true,noTagsView:true}},
  {path:'/app-center',name:'WorkApplicationCenterRoute',component:()=>import('@/views/work/appliance/Portal.vue'),meta:{title:'应用中心',hidden:true,canTo:true,noCache:true,noTagsView:true}},""")
edit(WEB,'views/work/appliance/BusinessApplication.vue',"const canDesign=computed(()=>['OWNER','DESIGNER'].includes(model.value.role)),canWrite=computed(()=>canDesign.value||model.value.role==='EDITOR')","const canDesign=computed(()=>!!model.value.canDesign),canWrite=computed(()=>!!model.value.canWrite)")
edit(WEB,'views/work/appliance/BusinessApplication.vue',"VIEWER:'查看者'","VIEWER:'查看者',DATA_MANAGER:'数据管理员'")
edit(WEB,'views/work/appliance/BusinessApplication.vue','<el-tab-pane label="使用应用"','<el-tab-pane v-if="model.canRead" label="使用应用"')
edit(WEB,'views/work/appliance/BusinessApplication.vue','v-if="canDesign" type="primary" @click="save(true)"','v-if="canDesign&&model.canPublish" type="primary" @click="save(true)"')
edit(WEB,'views/work/appliance/BusinessApplication.vue','if(model.value.publishedVersion){','if(model.value.publishedVersion&&model.value.canRead){')
edit(WEB,'views/work/appliance/BusinessApplication.vue','v-if="model.role===\'OWNER\'" label="成员权限"','v-if="model.role===\'OWNER\'&&!model.portalId" label="成员权限"')
edit(WEB,'views/work/appliance/BusinessApplication.vue','<el-space><el-button @click="$emit(\'close\')">','<el-space><el-button v-if="model.canPublish" @click="distribution">发布给员工</el-button><el-button @click="$emit(\'close\')">')
edit(WEB,'views/work/appliance/BusinessApplication.vue',"const props=defineProps", "const router=useRouter();const distribution=async()=>{try{const entry=await request.post({url:'/work/portal/apps',data:{kind:'BUSINESS',resourceId:props.appId}});router.push({path:'/app-center',query:{tab:'manage',entry:entry.id}})}catch(e:any){ElMessage.error(e.message)}}\nconst props=defineProps")
# Data-bearing embedded tabs must not attempt access for a designer without data grants.
p=WEB/'views/work/appliance/BusinessApplication.vue';s=p.read_text('utf8')
for label in ['数据与联动','业务核对','AI 应用','资料与规范报告']:
 s=s.replace('<el-tab-pane label="'+label+'"','<el-tab-pane v-if="model.canRead" label="'+label+'"')
p.write_text(s,'utf8')
edit(WEB,'views/work/appliance/index.vue','<el-button @click="load">刷新工作空间</el-button>','<el-space><el-button type="primary" plain @click="router.push(\'/app-center\')">员工应用中心</el-button><el-button @click="load">刷新工作空间</el-button></el-space>')
edit(WEB,'views/work/appliance/index.vue',"const businessId=ref('')","const businessId=ref(String(useRoute().query.app||''))")
edit(WEB,'views/work/forms/index.vue','v-else type="primary" :loading="saving" @click="save"','v-else-if="current.canDesign" type="primary" :loading="saving" @click="save"')
edit(WEB,'views/work/forms/index.vue','<el-button type="primary" plain @click="edit(app.id)">','<el-button v-if="app.canDesign" type="primary" plain @click="edit(app.id)">')
edit(WEB,'views/work/forms/index.vue','<el-button @click="edit(app.id,\'results\')">','<el-button v-if="app.canData" @click="edit(app.id,\'results\')">')
edit(WEB,'views/work/forms/index.vue','<el-button text @click="duplicate(app)">','<el-button v-if="app.canDesign" text @click="duplicate(app)">')
p=WEB/'views/work/forms/index.vue';s=p.read_text('utf8')
for label in ['1. 页面设置','2. 拖拽表单','3. 布局与联动','4. 提交后流程']:
 s=s.replace('<el-tab-pane label="'+label+'"','<el-tab-pane v-if="current.canDesign" label="'+label+'"')
s=s.replace('<el-tab-pane label="5. 预览与发布"','<el-tab-pane v-if="current.canPublish" label="5. 预览与发布"').replace('<el-tab-pane label="6. 收集与办理"','<el-tab-pane v-if="current.canData" label="6. 收集与办理"')
s=s.replace('onMounted(load)',"onMounted(async()=>{await load();const id=String(useRoute().query.app||'');if(id)await edit(id)})")
s=s.replace('tab.value=target;','tab.value=current.value.canDesign?target:\'results\';')
s=s.replace('<h2>发布为一个可填写的网页</h2>','<h2>发布为一个可填写的网页</h2><el-button type="primary" plain @click="distribution">发布给员工 · 设置权限</el-button>')
s=s.replace('const publicUrl=',"const router=useRouter();const distribution=async()=>{if(!current.value)return;const e=await request.post({url:'/work/portal/apps',data:{kind:'FORM',resourceId:current.value.id}});router.push({path:'/app-center',query:{tab:'manage',entry:e.id}})}\nconst publicUrl=")
s=s.replace("import ExperienceRenderer from './ExperienceRenderer.vue'","import ExperienceRenderer from './ExperienceRenderer.vue'\nimport request from '@/config/axios'")
p.write_text(s,'utf8')
edit(WEB,'api/work/forms.ts','export interface FormApp {','export interface FormApp {canDesign:boolean;canData:boolean;canPublish:boolean;')
edit(WEB,'views/work/appliance/PortalRuntime.vue','label="办理中" value="PROCESSING"','label="办理中" value="ACTIVE"')
edit(WEB,'views/work/appliance/PortalRuntime.vue','<el-option label="已关闭" value="CLOSED"/>','')
BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
edit(BASE,'appliance/WorkPortalService.java','if("BUSINESS".equals(e.get("kind")))out.put("runtime",business.runtime(e.get("resource_id").toString()));return out;}','if("BUSINESS".equals(e.get("kind"))){out.put("runtime",business.runtime(e.get("resource_id").toString()));out.put("defaultPage",s.parse(e.get("binding_json")).path("page").asText());}return out;}')
edit(BASE,'appliance/WorkPortalService.java','public Object configure(String id,JsonNode input){acl.require','public Object configure(String id,JsonNode input){acl.require')
print('Employee entry, publication settings and authoring capability flags connected')
