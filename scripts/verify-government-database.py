"""Verify the government payload against typed SQL rows and preserve prior deliveries."""
import json
from pathlib import Path
from screen_data_qa import instances, rows, quote

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / '.runtime/government-screen'
definition = json.loads((ROOT / 'extensions/screen-kit/safety-products.json').read_text('utf8'))['products']['government-v1']
evidence = []
for target in ['saas', 'standalone']:
    receipt = json.loads((FOLDER / (target + '.json')).read_text('utf8'))
    where = ' WHERE tenant_id=' + str(receipt['tenantId']) + ' AND product=' + quote('government-v1') + ' AND instance_id=' + quote(receipt['id'])
    parent = rows(target, 'work_screen_instance', ['payload', 'revision', 'data_kind'], ' WHERE id=' + quote(receipt['id']))[0]
    payload = json.loads(parent['payload']) if isinstance(parent['payload'], str) else parent['payload']
    metrics = {r['metric_key']: r['numeric_value'] for r in rows(target, 'work_screen_metric', ['metric_key', 'numeric_value'], where)}
    assert metrics == payload['metrics']
    points = rows(target, 'work_screen_chart_point', ['chart_key', 'point_label', 'numeric_value'], where, ' ORDER BY chart_key,sort_order')
    for key, values in payload['charts'].items():
        assert [{'label': r['point_label'], 'value': r['numeric_value']} for r in points if r['chart_key'] == key] == values
    counts = {}
    for collection in definition['collections']:
        values = rows(target, collection['table'], [f['column'] for f in collection['fields']], where, ' ORDER BY sort_order')
        data = [{f['key']: row[f['column']] for f in collection['fields']} for row in values]
        assert data == payload[collection['key']], collection['key'] + ' differs from SQL'
        counts[collection['key']] = len(data)
    assert parent['revision'] == 1 and parent['data_kind'] == 'demo'
    before = json.loads((FOLDER / (target + '-before.json')).read_text('utf8'))
    current = {row['id']: row for row in instances(target)}
    for row in before['instances']:
        assert current.get(row['id']) == row, 'Original instance modified: ' + row['id']
    members = rows(target, 'work_screen_member', ['tenant_id', 'instance_id', 'user_id', 'access_role', 'created_at'], order=' ORDER BY tenant_id,instance_id,user_id')
    assert members == before['members'], 'Original member grants changed'
    if target == 'saas':
        assert rows(target, 'system_tenant_package', ['id', 'menu_ids'], order=' ORDER BY id') == before['packages'], 'Existing customer packages changed'
    evidence.append({'target': target, 'domainRows': counts, 'metrics': len(metrics), 'chartPoints': len(points),
        'originalInstancesPreserved': len(before['instances']), 'memberGrantsPreserved': True, 'revision': parent['revision']})
    print('PASS', target, counts, 'prior instances preserved:', len(before['instances']))
(FOLDER / 'qa/database.json').write_text(json.dumps({'verified': evidence}, indent=2), 'utf8')
