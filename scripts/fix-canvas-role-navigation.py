from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'app/yudao-ui-admin-vue3/src/views/work'
p=WEB/'appliance/WorkspaceJourney.vue';s=p.read_text('utf8').replace("import request from '@/config/axios'", "import request from '@/config/axios'\nimport {checkPermi} from '@/utils/permission'")
s=s.replace('for(const id of formIds.value)try', "if(checkPermi(['work:forms:query']))for(const id of formIds.value)try")
s=s.replace("const sections=[", "const sections=[").replace("name:'AI 助手',icon:'ep:cpu'}]", "name:'AI 助手',icon:'ep:cpu'}].filter(n=>n.key!=='ai'||checkPermi(['work:ai-studio:query']))")
p.write_text(s,'utf8')
p=WEB/'appliance/index.vue';s=p.read_text('utf8').replace("import request from '@/config/axios'", "import request from '@/config/axios'\nimport {checkPermi} from '@/utils/permission'")
s=s.replace('<button :class="{active:tab===\'ai\'}"', '<button v-if="checkPermi([\'work:ai-studio:query\'])" :class="{active:tab===\'ai\'}"')
s=s.replace('<button :class="{active:tab===\'collection\'}"', '<button v-if="checkPermi([\'work:forms:query\'])" :class="{active:tab===\'collection\'}"')
p.write_text(s,'utf8')
p=WEB/'forms/index.vue';s=p.read_text('utf8').replace("import request from '@/config/axios'", "import request from '@/config/axios'\nimport {checkPermi} from '@/utils/permission'")
s=s.replace('Promise.all([FormsApi.list(),FormsApi.options()])', "Promise.all([FormsApi.list(),checkPermi(['work:forms:design'])?FormsApi.options():Promise.resolve({bpmAvailable:false,users:[]})])")
p.write_text(s,'utf8')
for name in ['publish-canvas-web.ps1','freeze-canvas-workspace.py']:
 p=ROOT/'scripts'/name;s=p.read_text('utf8').replace('web-canvas-v6-dist','web-canvas-v7-dist')
 if name.startswith('freeze'):s=s.replace("'2026.11.26.6'", "'2026.11.26.7'").replace('deliverables/work-appliance-2026.11.26.5','deliverables/work-appliance-2026.11.26.6')
 p.write_text(s,'utf8')
p=ROOT/'scripts/upgrade-canvas-web-only.py';s=p.read_text('utf8').replace('deliverables/work-appliance-2026.11.26.6','deliverables/work-appliance-2026.11.26.7');p.write_text(s,'utf8')
print('Read-only reviewers no longer request design-only metadata')
