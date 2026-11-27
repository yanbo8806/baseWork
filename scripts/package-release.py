"""Package shared compiled applications without runtime/customer secrets."""
import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from standalone_sql import clean_base, migration, digest

ROOT = Path(__file__).resolve().parents[1]

def package(version, destination, frontend, core_only=False):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}', version): raise ValueError('Invalid release version')
    destination = Path(destination).resolve()
    frontend = Path(frontend).resolve()
    if destination.exists(): raise ValueError('Release already exists; never overwrite an immutable release')
    if destination == ROOT or destination in ROOT.parents: raise ValueError('Invalid release directory')
    jar = ROOT / 'app/yudao/yudao-server/target/yudao-server.jar'
    if not jar.is_file() or not (frontend/'index.html').is_file(): raise ValueError('Build backend and frontend before packaging')
    import zipfile
    with zipfile.ZipFile(jar) as archive:
        if 'BOOT-INF/classes/cn/iocoder/yudao/server/work/WorkDeployment.class' not in archive.namelist():
            raise ValueError('Backend artifact lacks deployment-mode support')
    policy = json.loads((ROOT/'deploy/migration-policy.json').read_text('utf8'))['migrations']
    migrations = sorted((ROOT/'deploy/mysql').glob('*.sql'))
    if {file.name for file in migrations} != set(policy): raise ValueError('Classify every migration in deploy/migration-policy.json before release')
    destination.mkdir(parents=True)
    def copy(source, relative):
        target = destination/relative; target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    copy(jar, 'api/app.jar')
    shutil.copytree(frontend, destination/'web')
    (destination/'static').mkdir()
    statics = {}
    optional_apps = {} if core_only else {'goview': 'app/yudao-ui-go-view/dist', 'mall': 'app/yudao-mall-uniapp/dist/work-h5', 'tourism': 'extensions/tourism-dashboard/dist', 'park': 'extensions/park/dist'}
    for key, source in optional_apps.items():
        source = ROOT/source
        if (source/'index.html').is_file():
            shutil.copytree(source, destination/'static'/key); statics[key] = True
    copy(ROOT/'deploy/application-work.yaml', 'config/application-work.yaml')
    copy(ROOT/'deploy/standalone/application-standalone.yaml', 'config/application-standalone.yaml')
    copy(ROOT/'deploy/standalone/compose.yaml', 'compose.yaml')
    copy(ROOT/'deploy/standalone/nginx.conf', 'nginx.conf')
    copy(ROOT/'deploy/modules.json', 'modules.json')
    copy(ROOT/'upstream-lock.json', 'upstream-lock.json')
    for label, directory in {'backend':'app/yudao','frontend':'app/yudao-ui-admin-vue3','goview':'app/yudao-ui-go-view','mall':'app/yudao-mall-uniapp'}.items():
        license_file=ROOT/directory/'LICENSE'
        if license_file.exists(): copy(license_file, 'licenses/'+label+'-LICENSE')
    copy(ROOT/'docs/license-inventory.md', 'licenses/inventory.md')
    copy(ROOT/'scripts/manage-standalone.py', 'manage.py')
    copy(ROOT/'scripts/standalone_sql.py', 'standalone_sql.py')
    copy(ROOT/'docs/standalone-edition.md', 'OPERATIONS.md')
    if (ROOT/'extensions/pipe-speech').is_dir():
        shutil.copytree(ROOT/'extensions/pipe-speech',destination/'speech',ignore=shutil.ignore_patterns('__pycache__'))
    if (ROOT/'docs/pipe-erp-delivery.md').is_file():
        copy(ROOT/'docs/pipe-erp-delivery.md', 'PIPE-ERP.md')
    if (ROOT/'docs/pipe-erp-advanced-demo.md').is_file():
        copy(ROOT/'docs/pipe-erp-advanced-demo.md', 'PIPE-DEMO.md')
    if (ROOT/'docs/pipe-external-integration-evidence.md').is_file():
        copy(ROOT/'docs/pipe-external-integration-evidence.md', 'PIPE-EXTERNAL-INTEGRATION.md')
    if (ROOT/'docs/pipe-erp-polish-verification.md').is_file():
        copy(ROOT/'docs/pipe-erp-polish-verification.md', 'PIPE-POLISH.md')
    if (ROOT/'docs/pipe-assistant-wecom-20261121.md').is_file():
        copy(ROOT/'docs/pipe-assistant-wecom-20261121.md', 'PIPE-ASSISTANT-WECOM.md')
    # Never include current customer branding, uploads or credentials in release defaults.
    copy(ROOT/'branding/presets/work.json', 'defaults/branding/presets/work.json')
    copy(ROOT/'branding/assets/work-logo.svg', 'defaults/branding/assets/work-logo.svg')
    copy(ROOT/'branding/assets/work-avatar.svg', 'defaults/branding/assets/work-avatar.svg')
    (destination/'schema').mkdir()
    (destination/'schema/base.sql').write_text(clean_base((ROOT/'app/yudao/sql/mysql/ruoyi-vue-pro.sql').read_text('utf8')), 'utf8', newline='\n')
    copy(ROOT/'app/yudao/sql/mysql/quartz.sql', 'schema/quartz.sql')
    (destination/'migrations').mkdir()
    records = []
    for file in migrations:
        source = file.read_text('utf8').replace('\r\n','\n')
        content = migration(source, policy[file.name])
        (destination/'migrations'/file.name).write_text(content, 'utf8', newline='\n')
        records.append({'name': file.name, 'policy': policy[file.name], 'sourceSha256': digest(source), 'sha256': digest(content)})
    files = {file.relative_to(destination).as_posix(): digest(file.read_bytes()) for file in sorted(destination.rglob('*')) if file.is_file()}
    manifest = {'schema': 1, 'version': version, 'builtAt': datetime.now(timezone.utc).isoformat(),
                'editions': ['saas','standalone'], 'databaseTrack': 'work-common-clean-v1',
                'artifactsSharedAcrossEditions': True, 'staticApps': statics, 'migrations': records, 'files': files}
    (destination/'release.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), 'utf8')
    print('Packaged release', version, 'at', destination)
    print('No customer accounts, deployment .env, current branding or database snapshots copied.')
    return destination

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--frontend-dir', default=str(ROOT/'app/yudao-ui-admin-vue3/dist'))
    parser.add_argument('--core-only', action='store_true', help='Omit separately built optional dashboards, mall and 3D demonstration apps')
    args = parser.parse_args()
    try: package(args.version, args.output, args.frontend_dir, args.core_only)
    except Exception as error: print('Release packaging failed:', error, file=sys.stderr); sys.exit(1)
