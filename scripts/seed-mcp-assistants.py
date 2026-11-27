"""Configure official MCP endpoints and executable native skills; leave paid keys for the user.

--refresh-content deliberately reapplies shipped prompts/skills for this release, retaining keys,
service status, model choices and resource bindings. Normal startup preserves user edits.
"""
from work_api import Api,ROOT
import json,sys
refresh_content='--refresh-content' in sys.argv
api=Api()
native=json.loads((ROOT/'.runtime/native-ai.json').read_text('utf8'))
presets=[
 ('time','time_mcp','时间与时区','http://time-mcp:8000/mcp',{'Authorization':'Bearer ${WORK_TIME_MCP_TOKEN}'},['get_current_time','convert_time']),
 ('baidu','baidu_maps','百度地图','https://mcp.map.baidu.com/mcp',{},['map_geocode','map_reverse_geocode','map_search_places','map_place_details','map_directions','map_directions_matrix','map_weather','map_road_traffic']),
 ('qcc-company','qcc_company','企查查工商','https://agent.qcc.com/mcp/company/stream',{},['get_company_by_query','verify_company_accuracy','get_company_profile','get_company_registration_info','get_shareholder_info','get_actual_controller','get_external_investments','get_branches']),
 ('qcc-risk','qcc_risk','企查查企业风险','https://agent.qcc.com/mcp/risk/stream',{},['get_business_exception','get_dishonest_info','get_judgment_debtor_info','get_administrative_penalty','get_serious_violation','get_equity_freeze','get_bankruptcy_reorganization']),
 ('qcc-operation','qcc_operation','企查查经营资质','https://agent.qcc.com/mcp/operation/stream',{},['get_qualifications','get_administrative_license','get_credit_evaluation','get_financing_records','get_bidding_info'])
]
mcps={}
existing=api('/ai1/mcp/page?pageNo=1&pageSize=100')['list']
for code,name,label,url,headers,allowed in presets:
    old=next((m for m in existing if json.loads(m.get('config') or '{}').get('workConnector')==code),None)
    if old:mcps[code]=old['id'];continue
    config={'transport':'http','url':url,'workConnector':code,'allowedTools':allowed}
    mcps[code]=api('/ai1/mcp/create',{'name':name,'transport':'http','url':url,'headers':headers,'config':json.dumps(config),'status':0 if code=='time' else 1,'remark':label+' · 官方 MCP 接入；Key 在工具与服务接入页配置' if code!='time' else '复用官方时间 MCP 实现，当前时间和时区换算，无需外部 Key'})
skills={}
for slug,description in [('executive-travel','会议出行：百度导航、耗时、实时路况与天气'),('partner-diligence','合作方核查：工商、关联企业、风险、资质与来源'),('meeting-brief','会前简报：议题、行程、合作方与材料清单')]:
    name='work-'+slug
    old=next((s for s in api('/ai1/skill/page?pageNo=1&pageSize=100')['list'] if s['name']==name),None)
    if old:sid=old['id']
    else:
        sid=api('/ai1/skill/create',{'name':name,'description':description,'version':'1.0.0','status':0})
    if not old or refresh_content:
        files=api('/ai1/skill/file/list?skillId='+str(sid));file=next(f for f in files if f['name']=='SKILL.md')
        api('/ai1/skill/file/update-content',{'id':file['id'],'content':(ROOT/f'deploy/demo/skills/{slug}.md').read_text('utf8')},method='PUT')
    skills[slug]=sid
definitions=[
 ('综合助手','会前简报、领导出行、合作方核查与日常业务协作。',['time','baidu','qcc-company','qcc-risk','qcc-operation'],['meeting-brief','executive-travel','partner-diligence']),
 ('出行秘书','按会议时间规划出发建议，查询百度路线、路况、天气与附近停车。',['time','baidu'],['executive-travel']),
 ('合作方尽调专家','以企查查查询结果核对企业主体、股东关联和合作风险。',['time','qcc-company','qcc-risk','qcc-operation'],['partner-diligence'])
]
agents=[]
for name,intro,mcp_codes,skill_codes in definitions:
    existing=api('/ai1/agent/page?pageNo=1&pageSize=100')['list'];old=next((a for a in existing if a['name']==name),None)
    prompt=f'你是{name}。先调用 queryIntegrationStatus 获取外部服务配置状态。遇到出行、尽调或会前简报，先用 Skill 读取对应技能，再按技能使用 MCP。{intro} 事实仅能来自本次工具结果或用户明确提供的信息，缺少数据时不要从模型记忆补充公司关联、地址、地点唯一性、路况或耗时。缺少 Key 时用两三段说明待配置、已有信息和下一步，禁止用假设数字充实答案。只问当前时间就只答工具返回时间及时差，不附带未计算的跨日换算举例。导航链接原样沿用工具返回的 URL。默认不超过400字；用户要求详细报告时再展开。不列内部工具名、调用参数和无关服务。用户提到现在或相对日期时调用 time_mcp__get_current_time。出行缺少起点/城市/会议时间时先确认，不把服务器IP当作用户位置。先锁定企业主体再查风险，通常最多8次外部查询，查询结果注明时间和来源。只要求写作时可整理所给材料。使用中文，不输出思考过程、密钥或内部配置。'
    if old:
        aid=old['id']
        if refresh_content:
            data=api('/ai1/agent/get?id='+str(aid))
            data['systemPrompt']=prompt+' IANA 时区 Asia/Shanghai 表示北京时间，不能据此把出发城市填成上海。导航城市参数只采用用户给定地址中的城市。'
            api('/ai1/agent/update',data,method='PUT')
    else:
        aid=api('/ai1/agent/create',{'name':name,'introduction':intro,'providerId':native['chatProviderId'],'modelId':native['chatModelId'],'systemPrompt':prompt+' IANA 时区 Asia/Shanghai 表示北京时间，不能据此把出发城市填成上海。导航城市参数只采用用户给定地址中的城市。','knowledgeBaseIds':[],'mcpIds':[mcps[c] for c in mcp_codes],'skillIds':[skills[c] for c in skill_codes],'memoryEnabled':False})
        api('/ai1/agent/update-status',{'id':aid,'status':0},method='PUT')
    agents.append({'id':aid,'name':name,'mcpCodes':mcp_codes,'skillIds':[skills[c] for c in skill_codes]})
(ROOT/'.runtime/mcp-assistants.json').write_text(json.dumps({'mcps':mcps,'skills':skills,'agents':agents},ensure_ascii=False,indent=2),'utf8')
print('Native MCP presets and 3 practical assistants initialized; external keys remain unconfigured')
