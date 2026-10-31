"""Archive and acknowledge only obsolete ota.version messages from our known virtual devices."""
from work_api import ROOT
import socket,json,time
env=dict(line.split('=',1) for line in (ROOT/'deploy/.env').read_text().splitlines() if '=' in line and not line.lstrip().startswith('#'))
known={d['id'] for d in json.loads((ROOT/'.runtime/native-devices.json').read_text('utf8'))}
connection=socket.create_connection(('127.0.0.1',int(env.get('REDIS_PORT','16379'))),timeout=10)
reader=connection.makefile('rb')
def read():
    line=reader.readline();kind=line[:1];value=line[1:-2]
    if kind==b'-':raise RuntimeError(value.decode())
    if kind==b':':return int(value)
    if kind==b'+':return value.decode()
    if kind==b'$':
        n=int(value)
        if n<0:return None
        body=reader.read(n);reader.read(2);return body.decode()
    if kind==b'*':return [read() for _ in range(int(value))]
    raise RuntimeError('Invalid Redis reply')
def command(*parts):
    data=[str(p).encode() for p in parts]
    connection.sendall(b'*'+str(len(data)).encode()+b'\r\n'+b''.join(b'$'+str(len(p)).encode()+b'\r\n'+p+b'\r\n' for p in data))
    return read()
command('AUTH',env['REDIS_PASSWORD'])
archive=[];stream='iot_device_message'
for item in command('XINFO','GROUPS',stream):
    group=dict(zip(item[::2],item[1::2]))['name']
    pending=command('XPENDING',stream,group,'-','+',1000)
    for entry in pending:
        record=command('XRANGE',stream,entry[0],entry[0])
        if not record:continue
        fields=record[0][1];payload=None
        for value in fields[1::2]:
            try:
                parsed=json.loads(value)
                if isinstance(parsed,dict) and parsed.get('method')=='ota.version' and parsed.get('tenantId')==1 and parsed.get('deviceId') in known:payload=parsed
            except (ValueError,TypeError):pass
        if payload:
            archive.append({'group':group,'record':record[0]})
if archive:
    target=ROOT/f'.runtime/obsolete-demo-messages-{time.time_ns()}.json'
    target.write_text(json.dumps(archive,ensure_ascii=False,indent=2),'utf8')
    for item in archive:command('XACK',stream,item['group'],item['record'][0])
print('Archived and acknowledged',len(archive),'obsolete simulator messages; valid messages and stream history retained')
connection.close()
