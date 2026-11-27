from pathlib import Path
p=Path(__file__).resolve().parent/'canvas-browser.cjs';s=p.read_text('utf8')
s=s.replace("await p.waitFor", "await p.waitFor")
s=s.replace("await d.getByText('P4',{exact:true}).last().waitFor();await pause(2600);", "await d.getByText('P4',{exact:true}).last().waitFor();await pause(9000);")
s=s.replace("assert.ok(f.url().includes('slice_id='+state.chart));await pause(2400);", "assert.ok(f.url().includes('slice_id='+state.chart));await f.waitForFunction(()=>document.querySelectorAll('canvas').length>0);await pause(9000);")
p.write_text(s,'utf8')
