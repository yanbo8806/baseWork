from pathlib import Path
for path in Path('/app/superset/static/assets').glob('*.js'):
 text=path.read_text()
 for needle in ['/colors?', 'mark_updated=false']:
  at=text.find(needle)
  if at>=0:print(path.name,text[max(0,at-700):at+700])
