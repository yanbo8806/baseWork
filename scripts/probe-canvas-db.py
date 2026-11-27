import json,importlib.util
from composition_api import client
from work_api import ROOT
spec=importlib.util.spec_from_file_location('native',ROOT/'scripts/canvas-tools-api.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
api,suffix=client();n=m.Native(api);n.gql('mutation {openSession(defaultLocale:"zh") {locale}}')
for name in ['Query','Mutation']:
 r=n.gql('{__type(name:'+json.dumps(name)+'){fields{name args{name type{kind name ofType{kind name ofType{kind name}}}} type{kind name ofType{kind name}}}}}')
 for f in r['__type']['fields']:
  if any(x in f['name'].lower() for x in ['sql','connect','context','async']):print(json.dumps(f))
