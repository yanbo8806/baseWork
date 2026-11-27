"""Verify real native MCP/Skill conversations and credential boundaries without paid provider keys."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import json
import secrets
import time
import urllib.request
import urllib.parse
from work_api import Api, ROOT, sql

api = Api()
demo = Api('demo')
manifest = json.loads((ROOT / '.runtime/mcp-assistants.json').read_text('utf8'))
checks = []
conversations = []

def check(name, condition=True):
    assert condition, name
    checks.append(name)
    print('PASS', name, flush=True)

rows = api('/work/integrations')
check('five service presets', {r['code'] for r in rows} == {'time', 'baidu', 'qcc-company', 'qcc-risk', 'qcc-operation'})
check('ordinary user can read availability', len(demo('/work/integrations')) == 5)
result = api('/work/integrations/time/test', {}, method='POST')
check('real time MCP initialize and tools/list', result['connectable'] and {t['name'] for t in result['tools']} == {'get_current_time', 'convert_time'})
check('ordinary user cannot change provider credentials', demo('/work/integrations/baidu/key', {'key': 'permission-check', 'revision': 0}, method='PUT', raw=True)['code'] == 403)
for provider in ['baidu', 'qcc']:
    row = next(r for r in rows if r['provider'] == provider)
    if row['configured']:
        print('SKIP existing user credential', provider, flush=True)
        continue
    result = api('/work/integrations/' + row['code'] + '/test', {}, method='POST')
    check(provider + ' missing-key test is explicit', not result['connectable'] and 'Key' in result['message'])
    result = api('/work/integrations/' + row['code'] + '/status', {'enabled': True}, method='PUT', raw=True)
    check(provider + ' cannot enable without key', result['code'] == 400)
    dummy = 'work-verification-' + secrets.token_urlsafe(20)
    saved = None
    try:
        saved = api('/work/integrations/' + provider + '/key', {'key': dummy, 'revision': 0}, method='PUT')
        stored = sql("SELECT ciphertext FROM work_mcp_secret WHERE tenant_id=1 AND provider='" + provider + "'")
        check(provider + ' credential encrypted at rest', bool(stored.strip()) and dummy not in stored)
        check(provider + ' credential absent from read APIs', dummy not in json.dumps(api('/work/integrations')) and dummy not in json.dumps(api('/ai1/mcp/page?pageNo=1&pageSize=100')))
        stale = api('/work/integrations/' + provider + '/key', {'key': dummy, 'revision': 0}, method='PUT', raw=True)
        check(provider + ' stale replacement rejected', stale['code'] == 409)
    finally:
        if saved:
            api('/work/integrations/' + provider + '/key?revision=' + str(saved['revision']), method='DELETE')
    check(provider + ' test credential removed', not any(r['configured'] for r in api('/work/integrations') if r['provider'] == provider))

def converse(name, prompt, expected_tools=(), expected_skill=False, account=api):
    agent = next(a for a in manifest['agents'] if a['name'] == name)
    sid = account('/ai1/session/create-my', {'agentId': agent['id'], 'title': 'MCP 验证 · ' + name})
    request = urllib.request.Request(account.base + '/ai1/session/message/send-stream', headers=account.headers,
        data=json.dumps({'sessionId': sid, 'content': prompt}, ensure_ascii=False).encode('utf8'))
    started = time.monotonic()
    with urllib.request.urlopen(request, timeout=210) as response:
        stream = response.read().decode('utf8')
    messages = account('/ai1/session/message/my-list?sessionId=' + str(sid))
    answer = next(m for m in reversed(messages) if m['role'] == 'assistant')
    calls = account('/work/ai/tool-calls?sessionId=' + str(sid))
    record = {'agent': name, 'sessionId': sid, 'messageId': answer['id'], 'seconds': round(time.monotonic()-started, 1),
              'answer': answer['content'], 'status': answer['status'], 'calls': calls}
    conversations.append(record)
    (ROOT / '.runtime/mcp-conversations.json').write_text(json.dumps(conversations, ensure_ascii=False, indent=2), 'utf8')
    (ROOT / f'.runtime/logs/mcp-stream-{sid}.txt').write_text(stream, 'utf8')
    check(name + ' real model completed', answer['status'] == 1 and bool(answer['content']))
    check(name + ' persisted actual tool calls', bool(calls) and all(c['status'] == 'completed' for c in calls))
    for expected in expected_tools:
        check(name + ' executed ' + expected, any(c['toolName'] == expected for c in calls))
    if expected_skill:
        check(name + ' actually read native skill', any(c['source'] == 'SKILL' for c in calls))
    filtered = account('/work/ai/tool-calls?sessionId=' + str(sid) + '&messageId=' + str(answer['id']))
    check(name + ' per-message trace filter', len(filtered) == len(calls) and all(c['messageId'] == answer['id'] for c in filtered))
    return record

time_case = converse('综合助手', '请使用时间 MCP 查询上海和伦敦现在的真实时间，并告诉我当前时差。', ['time_mcp__get_current_time'])
check('time MCP called for both timezones', sum(c['toolName'] == 'time_mcp__get_current_time' for c in time_case['calls']) >= 2)
check('ordinary user cannot read another user trace', demo('/work/ai/tool-calls?sessionId=' + str(time_case['sessionId']), raw=True)['code'] != 0)

travel = converse('出行秘书', '领导明天上午10点在北京国家会议中心开会，从北京中关村软件园出发，驾车，提前20分钟到。请按会议出行技能规划导航、耗时和拥堵；没有真实查询结果请明确说明。', ['queryIntegrationStatus', 'time_mcp__get_current_time'], expected_skill=True)
if not next(r for r in rows if r['code'] == 'baidu')['configured']:
    check('missing map key not fabricated as an executed query', not any(c['toolName'].startswith('baidu_maps__') for c in travel['calls']) and ('配置' in travel['answer'] or 'Key' in travel['answer']))

tomorrow = (datetime.now(ZoneInfo('Asia/Shanghai')) + timedelta(days=1)).date().isoformat()
estimate = converse('综合助手', f'请按会议出行技能帮我生成简短会前行程：会议是北京时间{tomorrow}上午10点，地点北京国家会议中心，起点北京中关村软件园；驾车耗时60分钟由我估计，提前20分钟到场。使用计算工具给出准确建议出发时间和百度导航链接，不需要查询实际路况。', ['calculateMeetingDeparture', 'buildBaiduNavigationLink'], expected_skill=True, account=demo)
check('departure calculation uses user estimate', '08:40' in estimate['answer'] or '8:40' in estimate['answer'] or '8点40' in estimate['answer'])
check('navigation link returned', 'https://api.map.baidu.com/direction?' in estimate['answer'])
check('navigation city comes from address rather than IANA timezone', 'region=北京' in urllib.parse.unquote(estimate['answer']))

diligence = converse('合作方尽调专家', '请按合作方核查技能核对华为技术有限公司的企业主体、关联企业和主要经营风险。若企查查未配置，告诉我如何继续，不要编造查询结果。', ['queryIntegrationStatus'], expected_skill=True)
if not next(r for r in rows if r['provider'] == 'qcc')['configured']:
    check('missing QCC key not fabricated as an executed query', not any(c['toolName'].startswith('qcc_') for c in diligence['calls']) and ('配置' in diligence['answer'] or 'Key' in diligence['answer']))

(ROOT / '.runtime/mcp-verification.json').write_text(json.dumps({'checks': checks, 'conversations': conversations}, ensure_ascii=False, indent=2), 'utf8')
print('PASS', len(checks), 'MCP integration checks; external provider business data requires user keys', flush=True)
