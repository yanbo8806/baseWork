from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];WEB=ROOT/'app/yudao-ui-admin-vue3/src'
p=WEB/'permission.ts';s=p.read_text('utf8');needle='        const redirectPath = from.query.redirect';s=s.replace(needle,"""        if (['/', '/index'].includes(to.path) && !from.query.redirect && userStore.getPermissions.has('work:portal:use') && !userStore.getPermissions.has('*:*:*') && !userStore.getPermissions.has('work:workspace:query')) {
          return next({path:'/app-center',replace:true})
        }
"""+needle);p.write_text(s,'utf8')
p=WEB/'views/work/appliance/Portal.vue';s=p.read_text('utf8').replace("checkPermi(['work:workspace:query','work:forms:design','work:ai-studio:design'])","checkPermi(['work:workspace:design','work:forms:design','work:ai-studio:design'])");p.write_text(s,'utf8')
p=WEB/'views/work/appliance/PortalRuntime.vue';s=p.read_text('utf8').replace("catch(e:any){error.value=e.message||'提交失败'}finally{sending.value=false}","catch(e:any){error.value=e.message||'提交失败';try{const refreshed=await request.get({url:base+'/form'});if(refreshed.version===form.value.version){form.value=refreshed;if(files.value.length){files.value=[];error.value+='；请重新上传附件后提交'}}else error.value+='；表单版本已变化，请刷新页面'}catch{}}finally{sending.value=false}")
s=s.replace('v-if="entry.rights.write" type="primary" @click="edit()"','v-if="entry.rights.write" type="primary" @click="edit()"').replace(':disabled="uploading" :loading="sending"',':disabled="uploading||!entry.rights.write" :loading="sending"')
p.write_text(s,'utf8')
print('Employee login landing and expired form retry improved')
