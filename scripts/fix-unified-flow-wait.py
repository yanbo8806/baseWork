from pathlib import Path
p=Path(__file__).resolve().parent/'test-unified-flow.cjs';s=p.read_text('utf8')
s=s.replace("const final=await api(base+'/flow-runs/'+run.id);assert.equal(final.state,'REJECTED');", "let final;for(let i=0;i<30;i++){final=await api(base+'/flow-runs/'+run.id);if(final.state==='REJECTED')break;await new Promise(resolve=>setTimeout(resolve,1000))}assert.equal(final.state,'REJECTED');")
p.write_text(s,'utf8')
