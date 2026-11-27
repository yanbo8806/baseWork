"""Exercise migration 68 in a disposable MySQL schema; never migrate the application's database."""
import json
import uuid
from pathlib import Path
from work_api import sql, quote

ROOT = Path(__file__).resolve().parents[1]
schema = 'qa_screen_data_' + uuid.uuid4().hex
checks = []
tick = chr(96)

def execute(statement):
    return sql('USE ' + tick + schema + tick + ';\n' + statement)

def json_rows(statement):
    # mysql -B escapes tabs/backslashes. HEX preserves JSON exactly, including multiline labels.
    return [json.loads(bytes.fromhex(line).decode('utf8')) for line in execute(statement).splitlines()]

def check(label, condition):
    assert condition, label
    checks.append(label)
    print('PASS', label, flush=True)

sql('CREATE DATABASE ' + tick + schema + tick + ' CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
try:
    execute((ROOT/'deploy/mysql/64-independent-screen-instances.sql').read_text('utf8'))
    execute("ALTER TABLE work_screen_instance ADD lifecycle VARCHAR(20) NOT NULL DEFAULT 'draft'")
    payload = {
        'schema': 'work.telecom-screen.v1',
        'meta': {'title': '客户“自己的”大屏', 'subtitle': '迁移保留\n多行说明', 'dataLabel': '演示 · 非生产', 'updatedAt': '2026-11-09T12:00:00+08:00'},
        'metrics': {'oltDevices': None, 'onlineRate': 99.9234567890123, 'broadbandChange': -3.2, 'openedToday': 0},
        'qualityTrend': [{'date': '11.09', 'value': None}, {'date': '11.08', 'value': 0}, {'date': '11.08', 'value': 19.23}],
        'issues': [{'name': '光纤"中断', 'value': 42.6}],
        'vipCustomers': ['医院', '学校'],
    }
    first, second = str(uuid.uuid4()), str(uuid.uuid4())
    for index, (identifier, data) in enumerate([(first, payload), (second, {**payload, 'qualityTrend': [], 'issues': [], 'vipCustomers': []})]):
        execute("INSERT INTO work_screen_instance (id,tenant_id,owner_user_id,product,name,data_kind,payload,revision,lifecycle) VALUES (" +
                ','.join(quote(v) for v in [identifier, 5+index, 9+index, 'telecom-v1', '迁移验证', 'customer', data, 7, 'published']) + ')')
    before = execute('SELECT id,tenant_id,owner_user_id,product,name,data_kind,payload,revision,lifecycle,created_at,updated_at FROM work_screen_instance ORDER BY id')
    execute((ROOT/'deploy/mysql/68-screen-relational-data.sql').read_text('utf8'))
    check('Existing instance data, dates, permissions scope and revisions are unchanged', before == execute('SELECT id,tenant_id,owner_user_id,product,name,data_kind,payload,revision,lifecycle,created_at,updated_at FROM work_screen_instance ORDER BY id'))
    scope = " WHERE tenant_id=5 AND product='telecom-v1' AND instance_id=" + quote(first)
    meta = json_rows("SELECT HEX(JSON_OBJECT('title',title,'subtitle',subtitle,'dataLabel',data_label,'updatedAt',data_updated_at)) FROM work_screen_dataset" + scope)[0]
    check('Unicode, escaped text, data label and timezone survive backfill', meta == payload['meta'])
    metrics = json_rows('SELECT HEX(JSON_OBJECTAGG(metric_key,numeric_value)) FROM work_screen_metric' + scope)[0]
    check('SQL null, zero, negative changes and double precision survive backfill', metrics == payload['metrics'])
    points = json_rows("SELECT HEX(JSON_OBJECT('date',point_label,'value',numeric_value)) FROM work_screen_chart_point" + scope + " AND chart_key='qualityTrend' ORDER BY sort_order")
    check('Chart ordering and duplicate labels are preserved', points == payload['qualityTrend'])
    issue = json_rows("SELECT HEX(JSON_OBJECT('name',point_label,'value',numeric_value)) FROM work_screen_chart_point" + scope + " AND chart_key='issues'")[0]
    check('Categorical charts are stored independently from trend rows', issue == payload['issues'][0])
    names = json_rows('SELECT HEX(JSON_QUOTE(item_text)) FROM work_screen_list_item' + scope + ' ORDER BY sort_order')
    check('Ordered customer labels survive backfill', names == payload['vipCustomers'])
    check('Empty collections stay empty; no sample data added by migration', execute('SELECT COUNT(*) FROM work_screen_chart_point WHERE instance_id=' + quote(second)).strip() == '0' and execute('SELECT COUNT(*) FROM work_screen_list_item WHERE instance_id=' + quote(second)).strip() == '0')
    try:
        execute("INSERT INTO work_screen_metric VALUES (6,'telecom-v1'," + quote(first) + ",'injected',777)")
        raise AssertionError('Foreign tenant row accepted')
    except RuntimeError:
        check('Composite foreign key rejects mismatched tenant and instance', True)
    output = ROOT/'.runtime/screen-data'
    output.mkdir(parents=True, exist_ok=True)
    (output/'migration-verification.json').write_text(json.dumps({'checks': checks}, ensure_ascii=False, indent=2), 'utf8')
finally:
    # Only the fresh, randomly named schema above can reach this deletion.
    assert schema.startswith('qa_screen_data_') and len(schema) == 47
    sql('DROP DATABASE ' + tick + schema + tick)
