// Build only the MIT upstream domain engine; execution uses the official Harness SDK below it.
const fs=require('node:fs'),path=require('node:path'),ts=require('typescript')
const source=path.join(__dirname,'vendor/superagent-core'),output=path.join(__dirname,'dist/core')
fs.mkdirSync(output,{recursive:true})
for(const file of fs.readdirSync(source).filter(f=>f.endsWith('.ts'))){
  const result=ts.transpileModule(fs.readFileSync(path.join(source,file),'utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext}}).outputText
    .replace(/(from\s+['"][^'"]+)\.ts(['"])/g,'$1.mjs$2')
  fs.writeFileSync(path.join(output,file.replace(/\.ts$/,'.mjs')),result)
}
console.log('Built upstream Superagent domain engine')
