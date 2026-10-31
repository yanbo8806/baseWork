"""Check CRLF compatibility without allowing changed migration text or re-executing SQL."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,runpy
from unittest.mock import patch

script=Path(__file__).with_name('migrate.py')
source=b'SELECT 1;\nSELECT 2;\n'
with TemporaryDirectory() as directory:
    root=Path(directory);(root/'scripts').mkdir();(root/'deploy/mysql').mkdir(parents=True)
    runner=root/'scripts/migrate.py';runner.write_bytes(script.read_bytes())
    migration=root/'deploy/mysql/40-test.sql';migration.write_bytes(source.replace(b'\n',b'\r\n'))
    legacy=hashlib.sha256(migration.read_bytes()).hexdigest();calls=[]
    def fake_run(command,input,**kwargs):
        query=input.decode();calls.append(query)
        from types import SimpleNamespace
        output=(legacy+'\n').encode() if query.startswith('SELECT checksum') else b''
        return SimpleNamespace(returncode=0,stdout=output,stderr=b'')
    with patch('subprocess.run',fake_run):runpy.run_path(str(runner))
    assert any(x.startswith('UPDATE work_schema_migration SET checksum=') for x in calls)
    assert not any(x.startswith('SELECT 1;') for x in calls)
    migration.write_bytes(b'SELECT 9;\n');calls.clear()
    try:
        with patch('subprocess.run',fake_run):runpy.run_path(str(runner))
    except RuntimeError as error:assert 'changed after application' in str(error)
    else:raise AssertionError('Modified applied migration was accepted')
    assert not any(x.startswith('UPDATE work_schema_migration') for x in calls)
print('PASS CRLF-only legacy checksum normalization and substantive SQL change rejection')
