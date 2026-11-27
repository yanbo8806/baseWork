import base64
import io
import unittest
from PIL import Image
from domain import html_tables,csv_bytes,validate_upload

class DomainTests(unittest.TestCase):
    def payload(self):
        stream=io.BytesIO();Image.new('RGB',(20,20),'white').save(stream,'PNG')
        return {'name':'table.png','content':base64.b64encode(stream.getvalue()).decode(),'requestKey':'testrequestkey123456'}
    def test_valid_local_image(self):
        raw,config=validate_upload(self.payload());self.assertTrue(raw);self.assertEqual(config['mode'],'region')
    def test_reject_paths_and_false_types(self):
        for name in ['../secret.png','..\\secret.png','C:secret.png']:
            with self.assertRaises(ValueError):validate_upload({**self.payload(),'name':name})
        for data in [{'maxPages':20},{'maxPages':True},{'content':'not-base64'},{'fields':'a,b'},{'task':'shell'}]:
            with self.assertRaises(ValueError):validate_upload({**self.payload(),**data})
    def test_merge_is_not_invented(self):
        table='<table><tr><th colspan="2">标题</th></tr><tr><td rowspan="2">A</td><td>12</td></tr><tr><td>18</td></tr></table>'
        self.assertEqual(html_tables(table),[[['标题',''],['A','12'],['','18']]])
    def test_csv_formula_injection(self):
        text=csv_bytes([['商品','=1+1','001']]).decode('utf8');self.assertIn("'=1+1",text);self.assertTrue(text.startswith('\ufeff'))
    def test_markdown_table(self):
        self.assertEqual(html_tables('|名称|数量|\n|---|---|\n|键盘|2|'),[[['名称','数量'],['键盘','2']]])
    def test_missing_table_is_empty(self):self.assertEqual(html_tables('无法看清'),[])
    def test_all_tables_are_kept(self):
        self.assertEqual(html_tables('<table><tr><td>A</td></tr></table><table><tr><td>B</td></tr></table>'),[[['A']],[['B']]])
    def test_single_backslash_is_rejected(self):
        with self.assertRaises(ValueError):validate_upload({**self.payload(),'name':'a'+chr(92)+'b.png'})
if __name__=='__main__':unittest.main()
