"""Complete shared context, published-schema reads and embedded distribution."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work'
JAVA=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'

p=JAVA/'aistudio/WorkAiStudioService.java';s=p.read_text('utf8')
s=s.replace('result.put("connectorCalledAt",row.get("connector_called_at"));return result;', '''result.put("connectorCalledAt",row.get("connector_called_at"));
        if(code.equals("workspace-review")){var c=jdbc.queryForMap("SELECT app_id,context_json FROM work_ai_studio_context WHERE run_id=? AND tenant_id=? AND user_id=?",id,scope.tenant(),scope.user());var stored=decode(c.get("context_json").toString());var context=new LinkedHashMap<String,Object>();context.put("appId",c.get("app_id"));for(String key:List.of("checkId","sourceId","datasetId"))if(stored.get(key)!=null)context.put(key,stored.get(key));result.put("context",context);}
        return result;''')
p.write_text(s,'utf8')

p=WEB/'appliance/WorkspaceAi.vue';s=p.read_text('utf8')
s=s.replace("code==='workspace-review'&&result?.status==='SUCCEEDED'", "code==='workspace-review'&&result?.status==='SUCCEEDED'&&result.context?.appId")
s=s.replace("emit('report',{appId:app,checkId:check,sourceId:dataSource,datasetId:dataSet})", "emit('report',{...result.context})")
s=s.replace('class="history-select" clearable', 'class="history-select" :disabled="running" clearable')
s=s.replace('placeholder="选择授权业务应用" @change="loadChecks"','placeholder="选择授权业务应用" :disabled="running" @change="loadChecks"')
for name in ['check','dataSource','dataSet','customerId']:
 s=s.replace('v-model="'+name+'"', 'v-model="'+name+'" :disabled="running"')
s=s.replace('v-model="message" type=', 'v-model="message" :disabled="running" type=')
s=s.replace("连接器会读取所选核对结果的固定快照，并在执行时复核业务权限。差异最多提供30项，完整数据在核对中心查看。", "核对使用已保存的结果；来源和统计按当前账号权限读取。AI 结论须结合原始资料复核。")
s=s.replace("watch(()=>props.context,applyContext,{deep:true})", "watch(()=>props.context,()=>applyContext().catch((e:any)=>{error.value=e.message}),{deep:true})")
s=s.replace("let timer:ReturnType<typeof setInterval>|undefined", "let timer:ReturnType<typeof setInterval>|undefined;let disposed=false")
s=s.replace("result.value=await StudioApi.get(result.value.id);if(!['QUEUED'", "const id=result.value.id;const next=await StudioApi.get(id);if(disposed||result.value?.id!==id)return;result.value=next;if(!['QUEUED'")
s=s.replace('onBeforeUnmount(()=>clearInterval(timer))', 'onBeforeUnmount(()=>{disposed=true;clearInterval(timer)})')
s=s.replace("customerId.value=result.value.customerId;prepareDraft();", "customerId.value=result.value.customerId;if(result.value.context){app.value=result.value.context.appId;await loadChecks();check.value=result.value.context.checkId||'';dataSource.value=result.value.context.sourceId||'';dataSet.value=result.value.context.datasetId||''}prepareDraft();")
p.write_text(s,'utf8')

p=WEB/'appliance/WorkspaceAnalysis.vue';s=p.read_text('utf8')
s=s.replace('canBi?:boolean','canBi?:boolean,active?:boolean,revision?:number')
s=s.replace("onMounted(async()=>{try{datasets.value=", "const load=async()=>{try{datasets.value=")
s=s.replace("chosen.value=props.initialDatasetId||datasets.value[0]?.id||'';", "chosen.value=datasets.value.some(d=>d.id===chosen.value)?chosen.value:props.initialDatasetId||datasets.value[0]?.id||'';")
s=s.replace("}catch(e:any){error.value=e.message}})\nwatch", "}catch(e:any){error.value=e.message}}\nonMounted(load)\nwatch(()=>[props.active,props.revision],()=>{if(props.active)load()})\nwatch")
s=s.replace("if(!chosen.value)return;busy.value", "if(!chosen.value){result.value=undefined;return}const id=chosen.value;busy.value")
s=s.replace("result.value=await request.get({url:", "const data=await request.get({url:")
s=s.replace("+'/query'})}catch", "+'/query'});if(id===chosen.value)result.value=data}catch")
p.write_text(s,'utf8')

p=WEB/'appliance/WorkspaceJourney.vue';s=p.read_text('utf8')
s=s.replace(':can-bi="tools.bi!==\'NONE\'"', ':can-bi="!!tools.bi&&tools.bi!==\'NONE\'" :active="section===\'analysis\'" :revision="revision"')
s=s.replace('<ApplicationResearch v-if=', '<ApplicationResearch :active="section===\'research\'" v-if=')
s=s.replace('const sections=', "const revision=ref(0)\nconst sections=")
s=s.replace("entities.value=r[0].definition.entities||[];", "entities.value=r[0].publishedVersion?(await request.get({url:base.value+'/model/runtime'})).definition.entities||[]:[];")
s=s.replace("tools.value=r[6].toolRoles;", "tools.value=r[6].toolRoles||{bi:'NONE',database:'NONE'};revision.value++;")
s=s.replace("const aiContext=computed(()=>({appId:props.appId,...context.value}))", "const aiContext=computed(()=>({...context.value,appId:props.appId}))")
s=s.replace("sources.length+entities.length", "entities.length+sources.filter(s=>s.kind!=='WORKSPACE'||s.definition.appId!==appId).length")
s=s.replace("@form=\"navigate('collection',$event)\"", "@form=\"openLinkedForm\"")
s=s.replace("const openTool=async", "const openLinkedForm=(ctx:any)=>{navigate('collection',ctx);const s=collectionSources.value.find(s=>s.definition.formId===ctx.formId);if(s)openForm(s,'fill')}\nconst openTool=async")
s=s.replace("f.publicPath:'/t/'", "f.publicPath+'?embedded=1':'/t/'")
p.write_text(s,'utf8')

for file in ['DataComposition.vue','BusinessChecks.vue']:
 p=WEB/'appliance'/file;s=p.read_text('utf8')
 s=s.replace('modelEntities.value=model.definition.entities;', "modelEntities.value=model.publishedVersion?(await request.get({url:"+('base' if file=='DataComposition.vue' else 'url')+".value+'/model/runtime'})).definition.entities:[];")
 if file=='DataComposition.vue':
  s=s.replace("@click=\"emit('ai',{appId:activeApp,checkId:runDetail.result.check.id})\"", '@click="continueAi(runDetail)"')
 p.write_text(s,'utf8')

p=WEB/'appliance/WorkspaceInbox.vue';s=p.read_text('utf8')
s=s.replace("t=>!props.appId||t.kind==='FORM'?( !props.appId||(props.formIds||[]).includes(t.app_id)):t.app_id===props.appId", "t=>!props.appId||(t.kind==='FORM'?(props.formIds||[]).includes(t.app_id):t.app_id===props.appId)")
s=s.replace("props.entities?.flatMap(e=>e.fields).find(f=>f.key===k)?.label||k", "review.value?.fields?.find((f:any)=>(f.key||f.field)===k)?.label||review.value?.fields?.find((f:any)=>(f.key||f.field)===k)?.title||props.entities?.flatMap(e=>e.fields).find(f=>f.key===k)?.label||k")
p.write_text(s,'utf8')

p=WEB/'appliance/ApplicationResearch.vue';s=p.read_text('utf8')
s=s.replace('canWrite:boolean,', 'canWrite:boolean,active?:boolean,')
s=s.replace("watch(()=>props.initialSourceId", "watch(()=>props.active,v=>{if(v)attempt(load)})\nwatch(()=>props.initialSourceId")
s=s.replace("watch(()=>props.initialReportId,v=>{if(v)openReport(v)})", "watch(()=>props.initialReportId,v=>{if(v)attempt(()=>openReport(v))})")
s=s.replace("if(reports.value.some((r:any)=>['RUNNING','QUEUED'].includes(r.status)))load()", "if(reports.value.some((r:any)=>['RUNNING','QUEUED'].includes(r.status)))load().catch((e:any)=>{error.value=e.message})")
p.write_text(s,'utf8')

p=WEB/'appliance/index.vue';s=p.read_text('utf8')
s=s.replace('onMounted, onBeforeUnmount', 'onMounted, onBeforeUnmount, watch')
s=s.replace("import { useRouter }", "import { useRouter, useRoute }")
s=s.replace("const openBusiness=(id:string,view:string,ctx:any={})=>{businessId.value=id;businessTab.value=view;businessContext.value=ctx;router.replace({path:'/workspace/home',query:{app:id,view}})}", "const openBusiness=(id:string,view:string,ctx:any={})=>{const query:any={app:id,view};for(const k of ['section','entity','checkId','sourceId','datasetId','runId','reportId','aiRunId'])if(ctx[k])query[k]=ctx[k];router.push({path:'/workspace/home',query})}")
s=s.replace("businessContext=ref<any>({})", "businessContext=ref<any>({...route.query})")
s=s.replace("const closeBusiness=()=>{businessId.value='';router.replace({path:'/workspace/home'});load()}", "const closeBusiness=()=>{router.push({path:'/workspace/home'});load()}\nwatch(()=>route.query,q=>{businessId.value=String(q.app||'');businessTab.value=String(q.view||'run');businessContext.value={...q}})")
s=s.replace("businessId.value=app.id}catch", "openBusiness(app.id,'model')}catch")
p.write_text(s,'utf8')

p=WEB/'forms/index.vue';s=p.read_text('utf8')
s=s.replace("import ResultBoard from './ResultBoard.vue'", "import ResultBoard from './ResultBoard.vue'\nimport PortalPublish from '../appliance/PortalPublish.vue'")
s=s.replace("const router=useRouter();const distribution=async()=>{if(!current.value)return;const e=await request.post({url:'/work/portal/apps',data:{kind:'FORM',resourceId:current.value.id}});router.push({path:'/app-center',query:{tab:'manage',entry:e.id}})}", "const publishing=ref('');const distribution=async()=>{if(!current.value)return;try{const e=await request.post({url:'/work/portal/apps',data:{kind:'FORM',resourceId:current.value.id}});publishing.value=e.id}catch(e:any){error.value=e.message}}")
s=s.replace(' </div>\n</template>', ''' <el-dialog :model-value="!!publishing" title="发布与访问权限" width="1120px" destroy-on-close @close="publishing=''" @closed="load"><PortalPublish v-if="publishing" :id="publishing" @done="publishing=''"/></el-dialog>
 </div>
</template>''')
s=s.replace('BUILD YOUR NEXT WORKFLOW', '收集资料 · 串联业务流程')
p.write_text(s,'utf8')
print('Unified context and embedded distribution completed')
