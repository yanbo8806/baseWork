from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work/appliance'
p=WEB/'WorkspaceJourney.vue';s=p.read_text('utf8');s=s.replace(':class="{active:section===n.key}" @click="section=n.key"',':class="{active:group===n.key}" @click="section=n.target"')
s=s.replace('</nav>\n <el-alert','</nav><div v-if="subsections.length>1" class="journey-subnav"><button v-for="n in subsections" :key="n.key" :class="{active:section===n.key}" @click="section=n.key">{{n.name}}</button></div>\n <el-alert')
a=s.index('const sections=');b=s.index('const stages=',a)
s=s[:a]+'''const sections=[{key:'overview',target:'overview',name:'办理概览',icon:'ep:compass'},{key:'data',target:'data',name:'业务资料',icon:'ep:coin'},{key:'operations',target:'inbox',name:'办理与审批',icon:'ep:checked'},{key:'results',target:'analysis',name:'分析与报告',icon:'ep:data-analysis'},{key:'ai',target:'ai',name:'AI 助手',icon:'ep:cpu'}]
const group=computed(()=>['data','collection'].includes(section.value)?'data':['checks','inbox','automation'].includes(section.value)?'operations':['analysis','research'].includes(section.value)?'results':section.value)
const subsections=computed(()=>group.value==='data'?[{key:'data',name:'数据与统计口径'},{key:'collection',name:'收集页面'}]:group.value==='operations'?[{key:'inbox',name:'待办事项'},{key:'checks',name:'业务核对'},{key:'automation',name:'自动办理与过程记录'}]:group.value==='results'?[{key:'analysis',name:'业务统计'},{key:'research',name:'资料与报告'}]:[])
const visited=ref(new Set([section.value]));watch(section,v=>visited.value.add(v))
const aiContext=computed(()=>({appId:props.appId,...context.value}))
''' +s[b:]
s=s.replace('v-if="section===\'data\'||section===\'automation\'" :key="section"','v-if="visited.has(\'data\')||visited.has(\'automation\')" v-show="section===\'data\'||section===\'automation\'"')
for value in ['checks','ai','analysis','inbox','research']:
 s=s.replace('v-if="section===\''+value+'\'" :', 'v-if="visited.has(\''+value+'\')" v-show="section===\''+value+'\'" :')
s=s.replace(':context="{appId,...context}"',':context="aiContext"')
s+='\n<style scoped>.journey-subnav{display:flex;gap:10px;margin:-10px 0 24px}.journey-subnav button{border:0;background:transparent;color:#7b8e81;padding:8px 12px;cursor:pointer;border-radius:6px}.journey-subnav .active{background:#edf4ee;color:#26674d;font-weight:600}</style>\n'
p.write_text(s,'utf8')
p=WEB/'WorkspaceAi.vue';s=p.read_text('utf8').replace('const context=async()', 'const applyContext=async()').replace('await context()', 'await applyContext()').replace('watch(()=>props.context,context,','watch(()=>props.context,applyContext,');s=s.replace("const applyContext=async()=>{if(props.context){code.value", "const applyContext=async()=>{if(props.context){clearInterval(timer);running.value=false;result.value=undefined;historyId.value='';code.value")
s=s.replace("const readHistory=async(id:string)=>{if(id){result.value=await StudioApi.get(id);code.value=result.value.applicationCode;message.value=result.value.message;customerId.value=result.value.customerId;prepareDraft()}}", "const readHistory=async(id:string)=>{if(!id)return;clearInterval(timer);try{result.value=await StudioApi.get(id);code.value=result.value.applicationCode;message.value=result.value.message;customerId.value=result.value.customerId;prepareDraft();running.value=['QUEUED','RUNNING'].includes(result.value.status);if(running.value)timer=setInterval(poll,4000)}catch(e:any){error.value=e.message;running.value=false}}")
s=s.replace('<h3>{{selected?.name}}</h3>','<h3>{{selected?.name}}</h3><el-alert v-if="selected&&!selected.enabled" :title="selected.reason||\'当前助手未启用\'" type="info" :closable="false"/>')
s=s.replace('<el-select v-model="check" clearable','<el-select v-model="check" @change="dataSource=\'\';dataSet=\'\'" clearable').replace('<el-select v-model="dataSource" clearable','<el-select v-model="dataSource" @change="check=\'\';dataSet=\'\'" clearable').replace('<el-select v-model="dataSet" clearable','<el-select v-model="dataSet" @change="check=\'\';dataSource=\'\'" clearable')
p.write_text(s,'utf8')
p=WEB/'index.vue';s=p.read_text('utf8').replace(':initial-tab="businessTab"',':initial-tab="businessTab" :initial-entity="businessContext.entity"');s=s.replace("['OWNER','DESIGNER','EDITOR'].includes(state.value.apps.find((a:any)=>a.id===researchApp.value)?.role)","!!state.value.apps.find((a:any)=>a.id===researchApp.value)?.canWrite")
s=s.replace('<button @click="openCollection">','<button v-if="state.canManageTools" :class="{active:tab===\'permissions\'}" @click="tab=\'permissions\'">成员与工具授权</button><button @click="openCollection">')
p.write_text(s,'utf8')
p=WEB/'DataComposition.vue';s=p.read_text('utf8');s=s.replace("if(!activeApp.value)return;const model=", "if(!activeApp.value)return;const model=")
s=s.replace("const previewOpen", "const previewOpen")
s=s.replace('const previewSource=(row:any)=>attempt(async()=>{preview.value=', 'const previewSource=(row:any)=>attempt(async()=>{activeSource.value=row;preview.value=')
s=s.replace(':prop="k" :label="k"',':prop="k" :label="activeSource?.definition.columns?.find((f:any)=>f.key===k)?.label||k"')
s=s.replace("filter(k=>!k.startsWith('_')||k==='_key')","filter(k=>!k.startsWith('_'))")
s=s.replace('const query=(row:any)=>attempt(async()=>{preview.value=', 'const query=(row:any)=>attempt(async()=>{activeSource.value=undefined;preview.value=')
s=s.replace('props.initialRunId)await openRun(props.initialRunId)','props.initialRunId)await openRun(props.initialRunId)')
p.write_text(s,'utf8')
print('Five business sections retain current inputs while moving through the same business')
