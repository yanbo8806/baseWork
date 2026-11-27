import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from standalone_sql import statements, clean_base, migration, target, digest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('manager',ROOT/'scripts/manage-standalone.py')
manager=importlib.util.module_from_spec(spec);spec.loader.exec_module(manager)

class SqlTests(unittest.TestCase):
    def test_quoted_semicolons_comments_and_escaped_quotes(self):
        sql="-- comment\nINSERT INTO system_menu VALUES ('a;b','it''s'); /* two */ CREATE TABLE x(id INT);"
        self.assertEqual(len(statements(sql)),2)
        self.assertIn("'a;b'",statements(sql)[0])
        self.assertRaises(ValueError,statements,"SELECT 'unclosed;")
    def test_clean_base_has_no_accounts_secrets_or_business_records(self):
        value=clean_base((ROOT/'app/yudao/sql/mysql/ruoyi-vue-pro.sql').read_text('utf8'))
        inserts=[target(s) for s in statements(value) if s.startswith('INSERT')]
        self.assertEqual(set(inserts),{'system_menu','system_dict_data','system_dict_type'})
        self.assertNotIn('DROP TABLE',value)
        self.assertNotIn('INSERT INTO '+chr(96)+'system_users',value)
    def test_mixed_migration_retains_only_navigation_and_schema(self):
        sql="CREATE TABLE x(id INT); INSERT INTO x VALUES(1); UPDATE system_users SET password='private'; INSERT INTO system_menu VALUES(1);"
        result=migration(sql,'schema-and-navigation')
        self.assertEqual(len(statements(result)),2)
        self.assertNotIn('private',result)
        self.assertEqual(statements(migration(sql,'demo')),[])
    def test_every_actual_migration_has_an_explicit_policy(self):
        policy=json.loads((ROOT/'deploy/migration-policy.json').read_text('utf8'))['migrations']
        self.assertEqual(set(policy),{file.name for file in (ROOT/'deploy/mysql').glob('*.sql')})
        for name,value in policy.items(): migration((ROOT/'deploy/mysql'/name).read_text('utf8'),value)
    def test_history_cannot_be_modified_or_removed(self):
        record={'name':'66-example.sql','sha256':'a'*64,'sourceSha256':'b'*64}
        with patch.object(manager,'sql',side_effect=['','66-example.sql\t'+'c'*64+'\t'+'a'*64]):
            self.assertRaises(ValueError,manager.migrate,[],ROOT,{'migrations':[record]})
    def test_modules_expand_dependencies_without_enabling_new_modules(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory)
            (folder/'modules.json').write_text((ROOT/'deploy/modules.json').read_text('utf8'),'utf8')
            self.assertEqual(manager.validate_modules(folder,['screen']),['screen'])
            self.assertEqual(manager.validate_modules(folder,['mall']),['mall','member','pay'])
            self.assertRaises(ValueError,manager.validate_modules,folder,['unknown'])
            self.assertRaises(ValueError,manager.validate_modules,folder,['iot'])
    def test_release_checksum_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);(folder/'data.txt').write_text('old','utf8')
            (folder/'release.json').write_text(json.dumps({'schema':1,'databaseTrack':'work-common-clean-v1','files':{'data.txt':digest('old')}}),'utf8')
            manager.checked_release(folder)
            (folder/'data.txt').write_text('modified','utf8')
            self.assertRaises(ValueError,manager.checked_release,folder)
    def test_ordinary_workspace_cannot_be_treated_as_an_installation(self):
        with tempfile.TemporaryDirectory() as directory:
            folder=Path(directory);(folder/'installation.json').write_text(json.dumps({'mode':'saas','project':'work-workbench'}),'utf8')
            self.assertRaises(ValueError,manager.load_install,folder)

if __name__=='__main__': unittest.main()
