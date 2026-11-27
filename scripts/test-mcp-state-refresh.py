"""Continue the user's affected thread against real MCP services; never change keys or old answers."""
import json
import sys
import time
import urllib.request
from work_api import Api, ROOT

sys.stdout.reconfigure(encoding='utf-8')
api = Api()
session_id = int(sys.argv[1]) if len(sys.argv) > 1 else 987654328
question = '请按合作方核查技能核对华为技术有限公司的企业主体、关联企业和主要经营风险。若企查查未配置，告诉我如何继续，不要编造查询结果。'
before = api('/ai1/session/message/my-list?sessionId=' + str(session_id))
latest_before = max(m['id'] for m in before)
snapshot = api('/work/integrations')
qcc = [item for item in snapshot if item['code'].startswith('qcc-')]
assert qcc and all(item['configured'] and item['enabled'] for item in qcc)
request = urllib.request.Request(api.base + '/ai1/session/message/send-stream', headers=api.headers,
    data=json.dumps({'sessionId': session_id, 'content': question}, ensure_ascii=False).encode('utf8'))
started = time.monotonic()
events = []
with urllib.request.urlopen(request, timeout=210) as response:
    for line in response:
        text = line.decode('utf8').strip()
        if text:
            events.append(text)
        if text.startswith('event:') and text not in ['event:ping', 'event:message']:
            print(text, flush=True)
        if time.monotonic() - started > 230:
            raise TimeoutError('Conversation exceeded verification window')
messages = api('/ai1/session/message/my-list?sessionId=' + str(session_id))
answer = next(m for m in reversed(messages) if m['role'] == 'assistant' and m['id'] > latest_before)
calls = api('/work/ai/tool-calls?sessionId=' + str(session_id) + '&messageId=' + str(answer['id']))
old_by_id = {m['id']: m for m in before}
checks = []


def check(name, condition):
    assert condition, name
    checks.append(name)
    print('PASS', name, flush=True)


record = {'sessionId': session_id, 'messageId': answer['id'], 'seconds': round(time.monotonic() - started, 1),
          'answer': answer, 'calls': calls, 'checks': checks}
proof = ROOT / '.runtime/mcp-state-refresh-verification.json'
proof.write_text(json.dumps(record, ensure_ascii=False, indent=2), 'utf8')
check('old session and previous messages preserved', all(m['content'] == old_by_id[m['id']]['content'] for m in messages if m['id'] in old_by_id))
check('fresh state read recorded on this new answer', any(c['toolName'] == 'queryIntegrationStatus' and c['status'] == 'completed' for c in calls))
status_call = next(c for c in calls if c['toolName'] == 'queryIntegrationStatus' and c['status'] == 'completed')
status = json.loads(status_call['result'])
check('all QCC services report current configured enabled state', all(r['configured'] and r['enabled'] and r.get('checkedAt') and r.get('tenantId') == 1 for r in status if r.get('code', '').startswith('qcc-')))
check('model attempted actual QCC queries in the existing conversation', any(c['toolName'].startswith('qcc_') for c in calls))
check('reply completed without repeating a missing-key claim', answer['status'] == 1 and not any(x in answer['content'] for x in ['未配置 API Key', '未配置API Key', '企查查未配置', '均未启用']))
print(json.dumps({'messageId': answer['id'], 'status': answer['status'], 'toolCalls': [{'name': c['toolName'], 'status': c['status']} for c in calls], 'answer': answer['content']}, ensure_ascii=False), flush=True)
proof.write_text(json.dumps(record, ensure_ascii=False, indent=2), 'utf8')
