"""Create instance secrets once. This never changes existing customer passwords."""
import json
from pathlib import Path
import secrets

ROOT=Path(__file__).resolve().parents[1]
destination=ROOT/'.runtime/maxkb'
destination.mkdir(parents=True,exist_ok=True)
for edition in ('standalone','integrated'):
    account=destination/(edition+'-private.json')
    config=json.loads(account.read_text(encoding='utf-8')) if account.exists() else {'username':'admin','adminPassword':secrets.token_urlsafe(24),
            'bridgeSecret':secrets.token_urlsafe(40),'dbPassword':secrets.token_urlsafe(24),'redisPassword':secrets.token_urlsafe(24),
            'baseUrl':'http://work-maxkb-demo-model-1:8080/v1','model':'work-maxkb-local','apiKey':'work-local'}
    config.setdefault('taskSecret',secrets.token_urlsafe(40))
    account.write_text(json.dumps(config,indent=2),encoding='utf-8')
    values={'WORK_BRIDGE_SECRET':config['bridgeSecret'],'POSTGRES_PASSWORD':config['dbPassword'],
            'MAXKB_DB_PASSWORD':config['dbPassword'],'REDIS_PASSWORD':config['redisPassword'],'MAXKB_REDIS_PASSWORD':config['redisPassword'],
            'MAXKB_HMAC_SIGNED_SERIALIZER_SECRET_KEY':config['taskSecret'],'MAXKB_SECRET_KEY':config['taskSecret']}
    (destination/(edition+'.env')).write_text('\n'.join(k+'='+v for k,v in values.items())+'\n',encoding='utf-8')
print('MaxKB demo private configuration ready in .runtime/maxkb (credentials not printed).')
