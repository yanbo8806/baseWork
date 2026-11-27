from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work'
p=WEB/'appliance/WorkspaceAi.vue';s=p.read_text('utf8')
s=s.replace("import {getTenantId} from '@/utils/auth'","import MarkdownIt from 'markdown-it'\nimport {createRequestId} from '@/utils/requestId'")
s=s.replace("datasetId?:string}}>()","datasetId?:string,aiRunId?:string},initialCode?:string}>()")
s=s.replace("state=ref<any>","emit=defineEmits(['report']),state=ref<any>",1)
s=s.replace("code=ref('workspace-review')","code=ref(props.initialCode||(props.context?.appId?'workspace-review':'knowledge'))")
s=s.replace("historyId=ref('')","historyId=ref(''),customerId=ref<number>(),draft=ref(''),nextTime=ref(''),saving=ref(false)",1)
old="const select=(a:any)=>{if(['sales','followup'].includes(a.code)){window.location.assign('/t/'+String(getTenantId())+'/ai-studio/apps');return}code.value=a.code;message.value=a.prompt;result.value=undefined}"
assert old in s;s=s.replace(old,"const select=(a:any)=>{if(running.value)return;code.value=a.code;message.value=a.prompt;result.value=undefined;historyId.value='';error.value=''}")
s=s.replace('<h2>Work AI 应用</h2><p>选择业务应用，将授权的核对依据交给智能体，结合制度知识形成解释与建议。</p>','<h2>AI 助手</h2><p>选择助手，在当前业务里完成查询、分析和跟进。</p>')
s=s.replace(':disabled="!state.canDesign"', 'v-if="state.canDesign"')
s=s.replace('@click="select(a)"','@click="select(a)" :disabled="running"')
s=s.replace('<el-select v-model="app"','<el-tag v-if="context?.appId" type="success">{{apps.find(a=>a.id===app)?.name||\'当前业务\'}}</el-tag><el-select v-else v-model="app"')
s=s.replace('<el-input v-model="message"','<el-form-item v-if="code===\'followup\'" label="关联客户"><el-select v-model="customerId" filterable placeholder="选择有权跟进的客户"><el-option v-for="c in state.customers||[]" :key="c.id" :value="c.id" :label="c.name"/></el-select></el-form-item><el-input v-model="message"')
s=s.replace(':disabled="!state.configured||(code===\'workspace-review\'&&!app)"',':disabled="!state.configured||!selected?.enabled||!message.trim()||(code===\'workspace-review\'&&!app)||(code===\'followup\'&&!customerId)"')
s=s.replace('<pre>{{result.result?.answer}}</pre>','<div class="answer-text" v-dompurify-html="renderedAnswer"/>')
s=s.replace('<p class="note">运行引擎：{{state.engine}}。输出为待复核建议，核对规则结论和业务审批以工作空间记录为准。</p>','<section v-if="result?.status===\'WAITING_CONFIRMATION\'" class="draft-panel"><h3>确认后保存到客户档案</h3><p>请核对内容与下次联系时间，确认后才写入客户跟进记录。</p><el-input v-model="draft" type="textarea" :rows="5" maxlength="2000"/><el-space wrap><el-date-picker v-model="nextTime" type="datetime" value-format="YYYY-MM-DDTHH:mm:ss" placeholder="下次联系时间"/><el-button @click="cancel" :disabled="saving">放弃草稿</el-button><el-button type="primary" :loading="saving" :disabled="!state.canConfirm||!draft.trim()||!nextTime" @click="confirm">确认保存到客户档案</el-button></el-space></section><el-alert v-if="result?.status===\'CONFIRMED\'" title="客户跟进已保存" type="success" :closable="false"/><el-button v-if="code===\'workspace-review\'&&result?.status===\'SUCCEEDED\'" class="mt-16px" @click="emit(\'report\',{appId:app,checkId:check,sourceId:dataSource,datasetId:dataSet})">沿用这些依据写报告</el-button>')
s=s.replace("WAITING_CONFIRMATION:'待确认'","WAITING_CONFIRMATION:'待确认',CONFIRMED:'已保存',CANCELLED:'已取消'")
s=s.replace("const loadChecks=", "const markdown=new MarkdownIt({html:false,linkify:false,breaks:true}),renderedAnswer=computed(()=>markdown.render(result.value?.result?.answer||''))\nconst prepareDraft=()=>{draft.value=(result.value?.result?.answer||'').slice(0,2000);nextTime.value=''}\nconst confirm=async()=>{if(!result.value)return;saving.value=true;try{await StudioApi.confirm(result.value.id,{content:draft.value,nextTime:nextTime.value});await readHistory(result.value.id)}catch(e:any){error.value=e.message}finally{saving.value=false}}\nconst cancel=async()=>{try{await StudioApi.cancel(result.value.id);await readHistory(result.value.id)}catch(e:any){error.value=e.message}}\nconst loadChecks=")
s=s.replace("dataSource.value='';dataSet.value=''", "dataSource.value='';dataSet.value=''")
s=s.replace("dataSet.value=props.context.datasetId||''}","dataSet.value=props.context.datasetId||'';if(props.context.aiRunId)await readHistory(props.context.aiRunId)}")
s=s.replace("message.value=result.value.message}}","message.value=result.value.message;customerId.value=result.value.customerId;prepareDraft()}}")
s=s.replace("history.value=await StudioApi.runs()}}catch","history.value=await StudioApi.runs();prepareDraft()}}catch")
s=s.replace("requestKey:'workspace_'+Date.now()+'_'+Math.random().toString(36).slice(2)","requestKey:createRequestId(),customerId:customerId.value")
s=s.replace("onMounted(async()=>{try{state.value=await StudioApi.bootstrap();history.value=await StudioApi.runs();apps.value=(await request.get({url:'/work/workspace/bootstrap'})).apps;app.value=apps.value[0]?.id||'';await loadChecks();await context()}catch(e:any){error.value=e.message||'AI 工作空间加载失败'}})","onMounted(async()=>{try{state.value=await StudioApi.bootstrap();history.value=await StudioApi.runs();try{apps.value=(await request.get({url:'/work/workspace/bootstrap'})).apps.filter((a:any)=>a.canRead)}catch{apps.value=[]}app.value=props.context?.appId||apps.value[0]?.id||'';if(app.value)await loadChecks();message.value=selected.value?.prompt||'';await context()}catch(e:any){error.value=e.message||'AI 工作空间加载失败'}})")
s=s.replace("watch(()=>props.context,context,{deep:true});", "watch(()=>props.context,context,{deep:true});watch(()=>props.initialCode,v=>{const a=state.value.applications.find((a:any)=>a.code===v);if(a)select(a)});")
s+='\n<style scoped>.draft-panel{padding:22px;background:#eff6f0;border-radius:10px;margin-top:20px}.draft-panel p{color:#71877c;font-size:13px}.draft-panel .el-select{width:100%}.answer-text{line-height:1.9;overflow-wrap:anywhere}.answer-text :deep(table){display:block;overflow:auto;border-collapse:collapse}.answer-text :deep(td),.answer-text :deep(th){padding:8px;border:1px solid #dfe8e1}.ai-layout aside{max-height:800px;overflow:auto}@media(max-width:850px){.ai-layout{grid-template-columns:1fr}.ai-layout aside{max-height:240px}.history-select{width:90%}}</style>\n'
p.write_text(s,'utf8')
(WEB/'ai-studio/index.vue').write_text('''<template><div class="ai-studio-page"><WorkspaceAi :initial-code="String(route.query.code||'knowledge')"/></div></template>
<script setup lang="ts">
import WorkspaceAi from '../appliance/WorkspaceAi.vue'
defineOptions({name:'WorkAiStudio'})
const route=useRoute()
</script>
<style scoped>.ai-studio-page{max-width:1500px;margin:auto;padding:24px;color:#29483f}</style>
''','utf8')
print('Unified AI renderer keeps all assistants and CRM confirmation on the same page')
