def main(text):
    text=str(text or '')
    present={k:any(word in text for word in words) for k,words in {'事实':['数量','时间','发现','问题','记录'],'原因':['原因','分析','待核实'],'措施':['措施','修复','检查','培训'],'责任':['责任','负责人'],'验证':['验证','复核','验收']}.items()}
    return {'checklist':present,'missingSections':[k for k,v in present.items() if not v],'coverage':sum(present.values()),'totalChecks':5,'warning':'结构检查不代表内容真实或整改完成'}
