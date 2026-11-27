exec(open(__file__.replace('retry-canvas-report.py','inspect-canvas-flow-report.py'),encoding='utf8').read().split(";print(json.dumps")[0])
assert r['state']=='FAILED' and report['status']=='FAILED'
a('/work/workspace/reports/'+report['id']+'/control',{'action':'RETRY'})
a('/work/workspace/apps/'+s['app']+'/flow-runs/'+r['id']+'/control',{'action':'RETRY'})
print('Retrying failed report step; approved update is not repeated')
