const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../app/yudao-ui-admin-vue3');
const {parse,compileScript,compileTemplate}=require(path.join(root,'node_modules/vue/compiler-sfc'));
const folder=path.join(root,'src/views/work/appliance');
let failures=0;
for(const file of [...fs.readdirSync(folder).filter(f=>f.endsWith('.vue')).map(f=>path.join(folder,f)),path.join(root,'src/views/work/ai-studio/index.vue'),path.join(root,'src/views/work/forms/index.vue')]){
 try{const {descriptor,errors}=parse(fs.readFileSync(file,'utf8'),{filename:file});if(errors.length)throw errors;
 const script=compileScript(descriptor,{id:'check'});
 const compiled=compileTemplate({source:descriptor.template.content,id:'check',filename:file,compilerOptions:{bindingMetadata:script.bindings,expressionPlugins:['typescript']}});
 if(compiled.errors.length)throw compiled.errors;
 }catch(e){console.error(path.basename(file),e);failures++;}
}
if(failures)process.exit(1);console.log('Unified workspace Vue components compile');
