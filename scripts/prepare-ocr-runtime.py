"""Create a local OCR service credential once; never print secret values."""
from pathlib import Path
import secrets
ROOT = Path(__file__).resolve().parents[1]
env = ROOT/'deploy/.env'
text = env.read_text('utf8')
if not any(line.startswith('WORK_OCR_TOKEN=') for line in text.splitlines()):
    with env.open('a', encoding='utf8') as output:
        output.write('\nWORK_OCR_TOKEN=' + secrets.token_urlsafe(32) + '\n')
for name in ['models', 'state', 'cache']:
    (ROOT/'.runtime/ocr'/name).mkdir(parents=True, exist_ok=True)
print('OCR runtime directories and private credential ready.')
