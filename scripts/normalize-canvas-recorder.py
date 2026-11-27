from pathlib import Path
p=Path(__file__).resolve().parent/'canvas-browser.cjs';s=p.read_text('utf8');chunk="const uploadResponse=page.waitForResponse(r=>r.url().endsWith('/attachments')&&r.request().method()==='POST');"
while chunk+chunk in s:s=s.replace(chunk+chunk,chunk)
p.write_text(s,'utf8')
