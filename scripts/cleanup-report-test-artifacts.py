"""Recoverably remove only known projects created by this task's local UI regression runs."""
import json
from work_api import Api, ROOT

def main():
    api = Api()
    # Explicitly audited test IDs, excluding seeded demo projects (1-14).
    test_ids = [15, 16, 17, 18, 19, 20, 21, 22, 23]
    examples = []
    for id in test_ids:
        project = api('/report/go-view/project/get?id=' + str(id))
        if project is None: continue
        if not (project['name'].startswith('企业经营总览 · 2026/11/2 ') or project['name'] == '企业经营总览（丰富演示）（模板）'):
            raise RuntimeError('Test artifact has unexpected user changes; left intact: ' + str(id))
        examples.append(project)
    backup = ROOT/'.runtime/report-ui-test-artifacts-backup.json'
    if examples:
        if backup.exists(): raise RuntimeError('Backup already exists; do not overwrite recovery data')
        backup.write_text(json.dumps(examples, ensure_ascii=False, indent=2), 'utf8')
        for project in examples: api('/report/go-view/project/delete?id=' + str(project['id']), method='DELETE')
    print('Archived', len(examples), 'test-only projects. Original examples retained; recovery snapshot:', backup.name)

if __name__ == '__main__': main()
