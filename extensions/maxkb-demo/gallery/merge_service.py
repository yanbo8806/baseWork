def main(triage,sla):
    import json
    if isinstance(triage,str):triage=json.loads(triage)
    if isinstance(sla,list):sla=json.loads(sla[0])
    if isinstance(sla,str):sla=json.loads(sla)
    return {'triage':triage,'service':sla,'nextAction':'收集缺失信息后，由服务台确认处理计划','executed':False}
