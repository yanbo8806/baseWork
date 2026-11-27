from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work'
p=WEB/'appliance/index.vue';s=p.read_text('utf8')
start=s.index('  <BusinessApplication');end=s.index('   <el-tabs',start)
old=s[start:end];nav=old[old.index('   <div class="workspace-nav">'):]
nav=nav.replace('@click="openCollection"', ':class="{active:tab===\'collection\'}" @click="tab=\'collection\'"').replace('@click="tool(\'bi\')"', ':class="{active:tab===\'bi\'}" @click="tab=\'bi\'"').replace('@click="tool(\'database\')"', ':class="{active:tab===\'database\'}" @click="tab=\'database\'"')
nav=nav.replace("@click=\"tab='journey'\"", "@click=\"tab='journey'\"")
replacement=nav+'''  <div v-if="businessId" class="current-business"><span>当前业务</span><b>{{state.apps.find((a:any)=>a.id===businessId)?.name||'业务应用'}}</b><el-button link @click="closeBusiness">切换业务</el-button></div>
  <WorkspaceTool v-if="visited.has('bi')" v-show="tab==='bi'" kind="bi" :app-name="businessName" @business="tab=businessId?'apps':'journey'"/>
  <WorkspaceTool v-if="visited.has('database')" v-show="tab==='database'" kind="database" :app-name="businessName" @business="tab=businessId?'apps':'journey'"/>
  <FormsStudio v-if="visited.has('collection')" v-show="tab==='collection'" :business-app-id="businessId||activeBusiness" :initial-form-id="collectionId" :initial-view="collectionView" embedded @open-page="openCollectionPage" @changed="load"/>
  <section v-if="pageUrl" v-show="tab==='collection-page'" class="collection-runtime"><el-button @click="tab='collection'">← 返回调研与收集</el-button><iframe :src="pageUrl" title="收集填写页面"/></section>
  <BusinessApplication v-if="businessId" v-show="tab==='apps'||tab==='journey'" :key="businessId" :app-id="businessId" :initial-tab="tab==='journey'?'journey':businessTab" :initial-entity="businessContext.entity" :initial-context="businessContext" @close="closeBusiness" @refresh="load" @tool="openTool"/>
  <template v-if="!businessId&&!current"><section v-show="tab==='apps'" class="hero"><div><span>本地运行 · 团队协作</span><h2>从业务搭建到团队使用</h2><p>资料、数据、审批与报告在同一工作台流转。</p><el-button type="primary" @click="createBusiness">创建业务应用 →</el-button></div><div class="hero-steps"><b>01 <small>搭建</small></b><i>→</i><b>02 <small>办理</small></b><i>→</i><b>03 <small>分析</small></b></div></section>
'''
s=s[:start]+replacement+s[end:]
# Leave global AI/reports/inbox available even when a business is selected.
s=s.replace('  <template v-if="!businessId&&!current"><section', '  <template v-if="!current"><section')
s=s.replace("v-show=\"tab==='apps'\" class=\"hero\"", "v-show=\"tab==='apps'&&!businessId\" class=\"hero\"")
s=s.replace('<el-tabs v-model="tab" class="workspace-panels">','<el-tabs v-model="tab" class="workspace-panels" v-show="!businessId||![\'apps\',\'journey\'].includes(tab)">')
s=s.replace("@records=\"(ctx:any)=>openBusiness(ctx.appId,'run',ctx)\"", "@records=\"(ctx:any)=>openBusiness(ctx.appId,'run',ctx)\" @tool=\"openTool\"")
s=s.replace("  <template v-else-if=\"current\">", "  <template v-if=\"current\">")
a=s.index(' <el-dialog v-model="toolOpen"');b=s.index('</el-dialog>',a)+len('</el-dialog>');s=s[:a]+s[b:]
s=s.replace("import WorkspaceInbox from './WorkspaceInbox.vue'", "import WorkspaceInbox from './WorkspaceInbox.vue'\nimport WorkspaceTool from './WorkspaceTool.vue'\nimport FormsStudio from '../forms/index.vue'")
a=s.index('const toolOpen=');b=s.index('const message=',a)
s=s[:a]+'''const visited=ref(new Set(['apps'])),collectionId=ref(''),collectionView=ref('page'),pageUrl=ref('')
const businessName=computed(()=>state.value.apps.find((a:any)=>a.id===(businessId.value||activeBusiness.value))?.name||'')
watch(tab,v=>{visited.value.add(v);if(!['apps','journey'].includes(v))router.replace({path:'/workspace/home',query:{...route.query,tool:v}})})
const openTool=(ctx:any)=>{const kind=typeof ctx==='string'?ctx:ctx.kind;if(kind==='collection'){collectionId.value=ctx.formId||'';collectionView.value=ctx.view||'page'}if(ctx.url){openCollectionPage(ctx.url);return}tab.value=kind;visited.value.add(kind)}
const openCollectionPage=(url:string)=>{pageUrl.value=url;tab.value='collection-page'}
''' + s[b:]
s=s.replace("tab=ref('apps')", "tab=ref(String(route.query.tool||'apps'))")
s=s.replace("const visited=ref(new Set(['apps']))", "const visited=ref(new Set([tab.value]))")
s=s.replace("router.push({path:'/workspace/home',query})}", "tab.value=view==='journey'?'journey':'apps';router.push({path:'/workspace/home',query})}")
s=s.replace("const closeBusiness=()=>{router.push({path:'/workspace/home'});load()}", "const closeBusiness=()=>{tab.value='apps';router.push({path:'/workspace/home'});load()}")
s=s.replace("businessContext.value={...q}})", "businessContext.value={...q};if(q.tool)tab.value=String(q.tool)})")
s+='\n<style scoped>.workspace-nav{position:sticky;top:0;z-index:12;background:#f5f8f7;padding:12px 0;margin:0 0 18px}.workspace header{margin-bottom:12px}.workspace header h1{font-size:25px}.current-business{display:flex;gap:12px;align-items:center;padding:12px 18px;border:1px solid #dce8df;border-radius:9px;background:#edf5ef;margin-bottom:18px}.current-business span{font-size:12px;color:#7c9185}.current-business .el-button{margin-left:auto}.collection-runtime iframe{width:100%;height:calc(100vh - 240px);min-height:650px;margin-top:15px;border:0}.workspace :deep(.form-studio){padding:0 8px}.workspace :deep(.form-studio header){padding-top:8px}</style>\n'
p.write_text(s,'utf8')
p=WEB/'appliance/WorkspaceJourney.vue';s=p.read_text('utf8');a=s.index(' <el-dialog v-model="panelOpen"');b=s.index('</el-dialog>',a)+len('</el-dialog>');s=s[:a]+s[b:]
s=s.replace("import {getTenantId} from '@/utils/auth'\n",'').replace("['records','refresh']", "['records','refresh','tool']")
s=s.replace(",panelOpen=ref(false),panelTitle=ref(''),panelUrl=ref('')",'')
a=s.index('const openForm=');b=s.index('onMounted(refresh)',a)
s=s[:a]+'''const openForm=(source:any,mode:string)=>{const f=forms.value[source.definition.formId];if(!f){error.value='当前账号没有此收集应用的访问权限';return}emit('tool',{kind:'collection',formId:f.id,view:mode==='results'?'results':'page',url:mode==='fill'?f.publicPath:undefined})}
const openLinkedForm=(ctx:any)=>{const s=collectionSources.value.find(s=>s.definition.formId===ctx.formId);if(s)openForm(s,'fill')}
const openTool=(kind:string)=>emit('tool',{kind})
''' +s[b:];p.write_text(s,'utf8')
p=WEB/'appliance/BusinessApplication.vue';s=p.read_text('utf8').replace("['close','refresh']", "['close','refresh','tool']");s=s.replace('@records="showRecords" @refresh="load"', '@records="showRecords" @refresh="load" @tool="emit(\'tool\',$event)"');p.write_text(s,'utf8')
# Forms become a native workspace component with business-aware source registration.
p=WEB/'forms/index.vue';s=p.read_text('utf8')
s=s.replace("defineOptions({name:'WorkFormStudio'})", "defineOptions({name:'WorkFormStudio'})\nconst props=defineProps<{businessAppId?:string,initialFormId?:string,initialView?:string,embedded?:boolean}>(),emit=defineEmits(['openPage','changed'])")
s=s.replace('<div class="form-studio">', '<div class="form-studio"><el-alert v-if="businessAppId" title="在当前业务中设计收集页；发布后自动关联为业务数据，可继续核对、分析和生成报告。" type="info" :closable="false"/>')
s=s.replace('填写页 ↗','填写页面').replace('打开填写页 ↗','打开填写页面')
s=s.replace("const openPage=(app:FormApp)=>window.open(location.origin+app.publicPath,'_blank','noopener,noreferrer')", "const openPage=(app:FormApp)=>{if(props.embedded)emit('openPage',app.publicPath);else window.open(location.origin+app.publicPath,'_blank','noopener,noreferrer')}")
s=s.replace("message.success('已发布，可复制填写链接')", "await linkBusiness(current.value);emit('changed');message.success('已发布，可分配使用人并继续办理')")
s=s.replace('const route=useRoute()', '''const linkBusiness=async(app:FormApp)=>{if(!props.businessAppId)return;const base='/work/workspace/apps/'+props.businessAppId;const model=await request.get({url:base+'/model'});if(!model.canDesign)return;const sources=await request.get({url:base+'/sources'});if(!sources.some((s:any)=>s.kind==='FORM'&&s.definition.formId===app.id))await request.post({url:base+'/sources',data:{name:app.name,kind:'FORM',definition:{formId:app.id}}})}
watch(()=>[props.initialFormId,props.initialView],()=>{if(props.initialFormId)edit(props.initialFormId,props.initialView||'page')})
const route=useRoute()''')
s=s.replace("const id=String(route.query.app||'');if(id)await edit(id,String(route.query.view||'page'))", "const id=props.initialFormId||(!props.embedded?String(route.query.app||''):'');if(id)await edit(id,props.initialView||String(route.query.view||'page'))")
p.write_text(s,'utf8')
print('Inline workspaces share navigation, keep editors mounted and carry current business')
