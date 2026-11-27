import fs from 'node:fs';
import {createSafetyDemo} from '../extensions/screen-kit/safety-data.mjs';
const folder='app/yudao/yudao-server/src/test/resources/safety';
fs.mkdirSync(folder,{recursive:true});
for(const p of ['fire-v1','geology-v1','government-v1'])fs.writeFileSync(folder+'/'+p+'.json',JSON.stringify(createSafetyDemo(p),null,2));
console.log('Prepared fixed, explicitly synthetic product fixtures');
