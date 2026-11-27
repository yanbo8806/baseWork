from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work/appliance'
JAVA=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work/appliance'
p=WEB/'BusinessApplication.vue';s=p.read_text('utf8')
for name in ['ApplicationResearch','BusinessChecks','DataComposition','WorkspaceAi']:
 s=s.replace("import "+name+" from './"+name+".vue'\n",'')
s=s.replace("const aiContext=ref<any>(),researchCheck=ref(''),researchDataset=ref('')\n",'');p.write_text(s,'utf8')
p=WEB/'index.vue';s=p.read_text('utf8').replace("import BusinessChecks from './BusinessChecks.vue'\n",'')
s=s.replace("const openAi=(ctx:any)=>openBusiness(ctx.appId,'journey',{...ctx,section:'ai'})\n",'').replace(",inbox=ref<any[]>([])",'')
s='\n'.join(line for line in s.split('\n') if not line.startswith('const decide='));p.write_text(s,'utf8')
p=WEB/'DataComposition.vue';s=p.read_text('utf8').replace(",tab=ref('sources')",'');p.write_text(s,'utf8')
p=JAVA/'WorkApplicationService.java';s=p.read_text('utf8').replace('n.put("data",s.parse(n.remove("data_json")));out.add(n);', 'n.put("data",s.parse(n.remove("data_json")));n.put("fields",WorkApplicationSchema.entity(published(first.get("app_id").toString()),first.get("entity_key").toString()).path("fields"));out.add(n);');p.write_text(s,'utf8')
p=JAVA/'WorkPortalService.java';s=p.read_text('utf8')
s=s.replace('q.answers_json,e.id AS entry_id,e.name FROM work_form_submission q JOIN work_portal_app e', 'q.answers_json,q.schema_json,e.id AS entry_id,COALESCE(e.name,f.name) AS name FROM work_form_submission q JOIN work_form_app f ON f.id=q.app_id AND f.tenant_id=q.tenant_id LEFT JOIN work_portal_app e')
s=s.replace('try{acl.require(row.get("entry_id").toString(),"data");forms.activity(', 'try{if(row.get("entry_id")!=null)acl.require(row.get("entry_id").toString(),"data");forms.activity(')
s=s.replace('row.put("data",s.parse(row.remove("answers_json")));out.add(row);', 'row.put("data",s.parse(row.remove("answers_json")));row.put("fields",s.parse(row.remove("schema_json")).path("rules"));out.add(row);')
p.write_text(s,'utf8')
print('Removed obsolete branches and included authorized legacy form approvals')
