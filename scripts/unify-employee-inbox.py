from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work/appliance'
p=WEB/'Portal.vue';s=p.read_text('utf8')
start=s.index('   <el-tab-pane :label="\'我的待办');end=s.index('</el-tab-pane>',start)+len('</el-tab-pane>')
s=s[:start]+'''   <el-tab-pane :label="'我的待办'+(tasks.length?'（'+tasks.length+'）':'')" name="inbox" lazy><WorkspaceInbox :allow-process="checkPermi(['work:workspace:query'])" @changed="load" @process="openProcess"/></el-tab-pane>'''+s[end:]
start=s.index('  <el-dialog :model-value="!!review"');end=s.index('</el-dialog>',start)+len('</el-dialog>');s=s[:start]+s[end:]
s=s.replace("import PortalPublish from './PortalPublish.vue'", "import PortalPublish from './PortalPublish.vue'\nimport WorkspaceInbox from './WorkspaceInbox.vue'")
s=s.replace(",review=ref<any>(),reason=ref('')",'')
s='\n'.join(line for line in s.split('\n') if not line.startswith('const decide='))
s=s.replace("const design=(a:any)", "const openProcess=(ctx:any)=>router.push({path:'/workspace/home',query:{app:ctx.appId,view:'journey',section:'automation',runId:ctx.runId}})\nconst design=(a:any)")
s=s.replace('>开发与数据中心</el-button>', '>业务工作台</el-button>')
p.write_text(s,'utf8')
p=WEB/'WorkspaceInbox.vue';s=p.read_text('utf8').replace('entities?:any[]','entities?:any[],allowProcess?:boolean')
s=s.replace('<el-button class="mt-16px" @click="openProcess">','<el-button v-if="allowProcess!==false" class="mt-16px" @click="openProcess">')
p.write_text(s,'utf8')
p=WEB/'WorkspaceAi.vue';s=p.read_text('utf8').replace("import {createRequestId}", "import {checkPermi} from '@/utils/permission'\nimport {createRequestId}")
s=s.replace("try{apps.value=(await request.get({url:'/work/workspace/bootstrap'})).apps.filter((a:any)=>a.canRead)}catch{apps.value=[]}", "if(props.context?.appId||checkPermi(['work:workspace:query']))try{apps.value=(await request.get({url:'/work/workspace/bootstrap'})).apps.filter((a:any)=>a.canRead)}catch{apps.value=[]}")
p.write_text(s,'utf8')
print('Employee and workspace share the same readable approval experience')
