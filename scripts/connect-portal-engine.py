from pathlib import Path
p=Path('extensions/maxkb-demo/bridge/views.py');t=p.read_text('utf8');old="app=next((a for a in manifest().get('apps',[]) if a['code']==data.get('app')),None)";new=old+'''
        if data.get('applicationId'):
            from application.models import Application,ApplicationVersion
            native=Application.objects.filter(id=data['applicationId'],workspace_id='default',is_publish=True).first()
            version=ApplicationVersion.objects.filter(application_id=data['applicationId']).order_by('-create_time').first()
            if not native or not version or str(version.id)!=data.get('version'):return JsonResponse({'error':'应用已更新或停止发布，请发布者重新确认版本'},status=409)
            app={'id':str(native.id),'code':'portal-native'}''';assert old in t;t=t.replace(old,new);t+='\nfrom work_bridge.catalog import urlpatterns as catalog_urls\nurlpatterns += catalog_urls\n';p.write_text(t,'utf8')
