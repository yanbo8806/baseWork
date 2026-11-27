def main(text):
    text=str(text or '')
    critical=['停机','中断','冒烟','断电','全部离线'];high=['频繁','失败','无法','异常']
    matches=[s for s in critical if s in text]
    severity='critical' if matches else 'high' if any(s in text for s in high) else 'normal'
    return {'severity':severity,'signals':matches or [s for s in high if s in text],'missing':[name for name,terms in [('设备编号',['ST-','GW-','编号']),('故障发生时间',['今天','昨天',':','点']),('已检查项目',['供电','网络','重启'])] if not any(s in text for s in terms)],'routing':'规则初筛，人工确认','autoExecuted':False}
