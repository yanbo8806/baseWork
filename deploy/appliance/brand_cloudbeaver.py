"""Version-pinned UI branding. Keep APIs, drivers, licenses and complete editor functionality."""
from pathlib import Path
import json,re,shutil
web=Path('/opt/cloudbeaver/web')
logo=Path('/tmp/work-logo.svg').read_text()
index=web/'index.html';text=index.read_text();assert '<title>CloudBeaver Community</title>' in text
text=text.replace('lang="en"','lang="zh-CN"').replace('<title>CloudBeaver Community</title>','<title>Work 数据库管理</title>').replace('Loading...','正在打开数据库工作台…')
text=re.sub(r'<svg xmlns="http://www.w3.org/2000/svg" width="197".*?</svg>', '<img src="{ROOT_URI}favicon.svg" width="90" height="90" alt="Work"/>',text,flags=re.S)
index.write_text(text)
for name in ['favicon.svg','icons/logo.svg','icons/logo_sm.svg','icons/logo_current_sm.svg','icons/product-logo_dark.svg','icons/product-logo_light.svg','icons/christmas_logo.svg']:(web/name).write_text(logo)
for name in ['favicon.png','favicon-32x32.png','apple-touch-icon.png']:shutil.copyfile('/tmp/work-icon.png',web/name)
shutil.copyfile('/tmp/work-icon.ico',web/'favicon.ico')
manifest=json.loads((web/'manifest.webmanifest').read_text());manifest.update(name='Work 数据库管理',short_name='Work 数据库',description='企业项目数据库与 SQL 工作台',id='/workspace/database/',start_url='/workspace/database/',scope='/workspace/database/')
(web/'manifest.webmanifest').write_text(json.dumps(manifest,ensure_ascii=False))
for path in web.rglob('*.js'):
    source=path.read_text()
    source=source.replace('`CloudBeaver Community Edition`','`Work 数据库管理`').replace('`CloudBeaver Community`','`Work 数据库管理`').replace('`CloudBeaver 社区版`','`Work 数据库管理`').replace('`CloudBeaver`','`Work 数据库管理`').replace('` CloudBeaver `','` Work `').replace('`CloudBeaver `','`Work `')
    path.write_text(source)
print('Work database branding applied to pinned CloudBeaver 26.2.5')
