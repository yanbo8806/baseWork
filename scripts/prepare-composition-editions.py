from pathlib import Path
for filename in ['seed-composition-promotion.py','test-composition-promotion.py','progress-composition-promotion.py']:
 p=Path('scripts')/filename;t=p.read_text('utf8').replace('api=Api();','from composition_api import client\napi,edition=client();')
 for stem in ['composition-demo','composition-run','composition-run-result']:
  t=t.replace("ROOT/'.runtime/appliance/"+stem+".json'","ROOT/('.runtime/appliance/"+stem+"'+edition+'.json')")
 t=t.replace("endpoint='http://127.0.0.1:8080/admin-api/work/forms-public/'", "endpoint=api.base+'/work/forms-public/'")
 p.write_text(t,'utf8')
for filename in ['scripts/install-appliance.py','scripts/configure-appliance-database.py']:
 p=Path(filename);t=p.read_text('utf8');needle="gql('{addConnectionsAccess(projectId:"
 lines=t.splitlines();out=[]
 for line in lines:
  if needle in line:out.append(line.replace('addConnectionsAccess','deleteConnectionsAccess'))
  out.append(line)
 p.write_text('\n'.join(out)+'\n','utf8')
print('Edition-specific demo clients ready')
