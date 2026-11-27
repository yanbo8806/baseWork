"""Build a pipe ERP handoff from a verified immutable release and an explicit source overlay allowlist."""
import argparse,json,shutil,hashlib,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--release',required=True);p.add_argument('--output',required=True);p.add_argument('--advanced',action='store_true');args=p.parse_args()
 release=Path(args.release).resolve();out=Path(args.output).resolve()
 if out.exists() or out==ROOT or out in ROOT.parents or release==out or release in out.parents:raise ValueError('Use a new handoff directory outside the release directory')
 archive=out.with_name(out.name+'.tar.gz')
 if archive.exists():raise ValueError('Archive already exists; never overwrite a handoff')
 manifest=json.loads((release/'release.json').read_text('utf8'))
 if manifest.get('staticApps'):raise ValueError('Pipe handoff requires a core-only release')
 for relative,expected in manifest['files'].items():
  f=(release/relative).resolve()
  if not f.is_relative_to(release) or hashlib.sha256(f.read_bytes()).hexdigest()!=expected:raise ValueError('Release verification failed: '+relative)
 files=['upstream-lock.json','deploy/modules.json','deploy/migration-policy.json','deploy/application-work.yaml','extensions/screen-kit/safety-products.json','branding/presets/work.json','branding/assets/work-logo.svg','branding/assets/work-avatar.svg']
 files += ['scripts/'+n for n in ['build-pipe.ps1','sync-module-catalog.py','package-release.py','manage-standalone.py','standalone_sql.py','verify-pipe-sources.py','verify-pipe-handoff.py','test-pipe-api.py','test-pipe-extended.py','test-pipe-ui.cjs','test-standalone-tooling.py']]
 files += ['docs/'+n for n in ['standalone-edition.md','license-inventory.md','pipe-erp-delivery.md','pipe-erp-verification.md']]
 files += [f.relative_to(ROOT).as_posix() for f in (ROOT/'deploy/mysql').glob('*.sql')]
 files += [f.relative_to(ROOT).as_posix() for f in (ROOT/'deploy/standalone').iterdir() if f.is_file() and f.suffix in ('.yaml','.conf')]
 files += ['patches/'+n+'.patch' for n in ['backend-work','frontend-work']]+['patches/'+prefix+kind+'.patch' for prefix in ['telecom-screen-','deployment-','safety-screen-','government-screen-','pipe-erp-'] for kind in ['backend','frontend']]
 evidence=['api-verification.json','extended-verification.json','ui-verification.json','desktop-home.png','mobile-home.png','mobile-training.png','production-list.png','leave-approval.png']
 if args.advanced:
  files += ['scripts/'+n for n in ['start-pipe-speech.py','pipe-device-simulator.py','prepare-pipe-demo-story.py','test-pipe-advanced.py','test-pipe-advanced-ui.cjs','test-pipe-advanced-forms.cjs','test-pipe-speech.py','create-pipe-speech-fixture.ps1']]
  files += ['docs/pipe-erp-advanced-demo.md','docs/pipe-erp-advanced-verification.md']
  files += [f.relative_to(ROOT).as_posix() for f in (ROOT/'extensions/pipe-speech').iterdir() if f.is_file()]
  evidence += ['advanced-verification.json','advanced-ui-verification.json','advanced-form-verification.json','speech-verification.json','advanced-knowledge.png','advanced-telemetry.png','advanced-schedule.png','advanced-capture.png','advanced-label.png','advanced-public-verify.png','advanced-mobile-knowledge.png']
 for name in evidence[:3]:
  result=json.loads((ROOT/'.runtime/pipe-erp'/name).read_text('utf8'))
  if result.get('version')!=manifest['version'] or not result.get('count'):raise ValueError('Verification must target this release: '+name)
 if args.advanced:
  for name in ['advanced-verification.json','advanced-ui-verification.json','advanced-form-verification.json','speech-verification.json']:
   result=json.loads((ROOT/'.runtime/pipe-erp'/name).read_text('utf8'))
   if result.get('version')!=manifest['version'] or not result.get('count'):raise ValueError('Advanced evidence must target this release: '+name)
 for relative in files:
  if not (ROOT/relative).is_file():raise ValueError('Missing source overlay file '+relative)
 for name in evidence:
  if not (ROOT/'.runtime/pipe-erp'/name).is_file():raise ValueError('Missing acceptance evidence '+name)
 out.mkdir(parents=True);shutil.copytree(release,out/'release')
 for relative in files:
  target=out/'source-overlay'/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/relative,target)
 shutil.copyfile(ROOT/'docs/pipe-erp-delivery.md',out/'README.md');shutil.copyfile(ROOT/'docs/pipe-erp-verification.md',out/'VERIFICATION.md')
 if args.advanced:
  (out/'README.md').write_text((ROOT/'docs/pipe-erp-delivery.md').read_text('utf8').replace('(pipe-erp-advanced-demo.md)','(DEMO.md)'),'utf8')
  (out/'VERIFICATION.md').write_text((ROOT/'docs/pipe-erp-verification.md').read_text('utf8').replace('(pipe-erp-advanced-verification.md)','(ADVANCED-VERIFICATION.md)'),'utf8')
  shutil.copyfile(ROOT/'docs/pipe-erp-advanced-demo.md',out/'DEMO.md');shutil.copyfile(ROOT/'docs/pipe-erp-advanced-verification.md',out/'ADVANCED-VERIFICATION.md')
  (out/'ADVANCED-VERIFICATION.md').write_text((ROOT/'docs/pipe-erp-advanced-verification.md').read_text('utf8').replace('(pipe-erp-advanced-demo.md)','(DEMO.md)'),'utf8')
  model=ROOT/'.runtime/pipe-erp/instance/speech-model'
  if not (model/'am/final.mdl').exists():raise ValueError('Verified offline speech model missing')
  shutil.copytree(model,out/'optional/speech-model')
  shutil.copyfile(ROOT/'extensions/pipe-speech/LICENSE',out/'optional/APACHE-2.0-LICENSE')
  shutil.copyfile(ROOT/'extensions/pipe-speech/NOTICE.md',out/'optional/SPEECH-NOTICE.md')
  shutil.copyfile(ROOT/'.runtime/pipe-erp/instance/speech-download/source.json',out/'optional/model-source.json')
 for name in evidence:
  target=out/'verification'/name;target.parent.mkdir(exist_ok=True);shutil.copyfile(ROOT/'.runtime/pipe-erp'/name,target)
 sums={f.relative_to(out).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.rglob('*')) if f.is_file()}
 (out/'SHA256SUMS.json').write_text(json.dumps(sums,ensure_ascii=False,indent=2),'utf8')
 with tarfile.open(archive,'w:gz') as target:target.add(out,arcname=out.name)
 print('Handoff: '+str(out));print('Archive: '+str(archive));print('Archive SHA256: '+hashlib.sha256(archive.read_bytes()).hexdigest());print('No QA credentials, customer databases or deployment secrets included.')
if __name__=='__main__':main()
