from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'app/yudao/yudao-server/src/main/java/cn/iocoder/yudao/server/work'
p=BASE/'forms/WorkFormService.java';s=p.read_text('utf8');s=s.replace('result.put("publicPath","/t/"+row.get("tenant_id")+"/forms/"+row.get("public_key"));','result.put("publicPath",pe!=null&&"INTERNAL".equals(pe.get("access_mode"))?"/t/"+row.get("tenant_id")+"/apps/"+pe.get("id"):"/t/"+row.get("tenant_id")+"/forms/"+row.get("public_key"));');p.write_text(s,'utf8')
p=ROOT/'extensions/maxkb-demo/bridge/catalog.py';s=p.read_text('utf8');s=s.replace("if version:items.append", "if version:items.append").replace("'connector':templates.get(str(app.id),{}).get('connector','')", "'connector':connector_of(version) or templates.get(str(app.id),{}).get('connector','')")
s=s.replace('@csrf_exempt','''def connector_of(version):
 values={n.get('properties',{}).get('node_data',{}).get('work_connector') for n in (version.work_flow or {}).get('nodes',[]) if n.get('type')=='tool-node'}-{None,''}
 if len(values)>1:raise ValueError('An application must use one reviewed business connector')
 value=next(iter(values),'')
 if value not in ('','workspace','sales','customer'):raise ValueError('Unknown business connector')
 return value

@csrf_exempt''',1);p.write_text(s,'utf8')
p=ROOT/'extensions/maxkb-demo/bridge/views.py';s=p.read_text('utf8');needle="app=next((a for a in manifest().get('apps',[]) if a['id']==str(native.id)),{'id':str(native.id),'code':'portal-native'})";assert needle in s;s=s.replace(needle,needle+"\n            from work_bridge.catalog import connector_of\n            app={**app,'connector':connector_of(version) or app.get('connector')}");p.write_text(s,'utf8')
print('Stable internal links and custom native business connector discovery updated')
