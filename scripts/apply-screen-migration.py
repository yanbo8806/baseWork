"""Apply only independent-screen migrations, without granting any customer package."""
from pathlib import Path
import hashlib
from work_api import sql, quote

root = Path(__file__).resolve().parents[1]
for name in ['64-independent-screen-instances.sql', '65-screen-product-module.sql', '66-screen-root-route.sql', '68-screen-relational-data.sql']:
    content = (root / 'deploy/mysql' / name).read_text(encoding='utf8').replace('\r\n', '\n')
    digest = hashlib.sha256(content.encode('utf8')).hexdigest()
    existing = sql('SELECT checksum FROM work_schema_migration WHERE name=' + quote(name)).strip()
    if existing and existing != digest:
        raise RuntimeError('Migration changed after application; add a new migration instead')
    if not existing:
        sql(content)
        sql('INSERT INTO work_schema_migration(name,checksum) VALUES (' + quote(name) + ',' + quote(digest) + ')')
        print('Applied', name, '; customer permissions unchanged; existing screen data preserved')
    else:
        print('Already applied:', name)
