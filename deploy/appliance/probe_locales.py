from pathlib import Path
for path in Path('/app/superset/static/assets').glob('*.js'):
 text=path.read_text()
 for needle in ['superset-logo-horiz','Apache Superset']:
  at=text.find(needle)
  if at>=0:print(path.name,needle,text[max(0,at-200):at+450])
