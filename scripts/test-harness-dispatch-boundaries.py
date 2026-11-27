"""Verify the actual custom delivery, caller isolation and original demo gates."""
import json, subprocess, tempfile, uuid
from pathlib import Path
from work_api import Api, ROOT

admin, demo = Api(), Api('demo')
proof = json.loads((ROOT / '.runtime/harness-dispatch-verification.json').read_text('utf8'))
task = admin('/work/harness/tasks/' + proof['task']['id'])
checks = []


def check(name, condition=True):
    assert condition, name
    checks.append(name)
    print('PASS', name, flush=True)


check('another user cannot read custom requirements or code', demo('/work/harness/tasks/' + task['id'], raw=True)['code'] != 0)
check('another user cannot accept custom task', demo('/work/harness/tasks/' + task['id'] + '/action', {'action': 'accept'}, raw=True)['code'] != 0)
check('custom history remains scoped to its submitting user', all(item['userId'] == demo.user for item in demo('/work/harness/tasks')))

tenant = json.loads((ROOT / '.runtime/tenant-demo.json').read_text('utf8'))['tenants'][0]
foreign = Api.__new__(Api)
foreign.base = admin.base
foreign.headers = {'Content-Type': 'application/json', 'tenant-id': str(tenant['id'])}
login = foreign('/system/auth/login', {'username': tenant['username'], 'password': tenant['password']})
foreign.headers['Authorization'] = 'Bearer ' + login['accessToken']
check('other tenant cannot read custom task', foreign('/work/harness/tasks/' + task['id'], raw=True)['code'] != 0)
check('unlicensed tenant cannot dispatch', foreign('/work/harness/tasks', {'scenarioId': 'custom', 'requestKey': str(uuid.uuid4()), **proof['expected']}, raw=True)['code'] != 0)

# Check all downloaded patch files with ordinary git, without applying to any user project.
with tempfile.TemporaryDirectory(prefix='harness-patch-') as directory:
    target = Path(directory)
    for item in task['files']:
        (target / item['name']).write_text(item['before'], 'utf8', newline='')
    patch = target / 'delivery.patch'
    patch.write_text(task['diff'], 'utf8', newline='')
    result = subprocess.run(['git', 'apply', '--check', str(patch)], cwd=target, capture_output=True)
    check('combined source/test/documentation patch applies cleanly', result.returncode == 0)

# Evaluate real delivered code under the task UID, with our separate assertions.
# No generated code is executed on the Windows host.
program = r"""
import {DatabaseSync} from 'node:sqlite';
import {spawnSync} from 'node:child_process';
const db=new DatabaseSync('/state/control/tasks.sqlite');
const id=process.argv[1],run=JSON.parse(db.prepare('select payload from runs where id=?').get(id).payload);
const assertions=process.argv[2];
const output=spawnSync('setpriv',['--reuid='+run.uid,'--regid='+run.uid,'--clear-groups','--no-new-privs','--bounding-set=-all','--inh-caps=-all','--ambient-caps=-all','node','--input-type=module','-e',assertions],
  {cwd:run.workspace,env:{PATH:'/usr/local/bin:/usr/bin:/bin',HOME:run.workspace},encoding:'utf8',timeout:20000,maxBuffer:20000});
console.log(output.stdout);console.error(output.stderr);process.exit(output.status===0?0:1);
"""
assertions = r"""
import assert from 'node:assert/strict';
import {rankCustomers} from './app.mjs';
const customers=Object.freeze([
  Object.freeze({name:'客户甲',overdueDays:2,amount:800}),
  Object.freeze({name:'客户乙',overdueDays:5,amount:100}),
  Object.freeze({name:'客户丙',overdueDays:2,amount:1500})
]);
const sorted=rankCustomers(customers);
assert.deepEqual(sorted.map(c=>c.name),['客户乙','客户丙','客户甲']);
assert.notEqual(sorted,customers);
assert.deepEqual(customers.map(c=>c.name),['客户甲','客户乙','客户丙']);
assert.deepEqual(rankCustomers([]),[]);
for(const input of [null,{},'bad'])assert.throws(()=>rankCustomers(input));
for(const customer of [{name:'',overdueDays:1,amount:1},{name:'客户',overdueDays:-1,amount:1},{name:'客户',overdueDays:1,amount:Infinity},{name:'客户',amount:1},{name:12,overdueDays:1,amount:1}])assert.throws(()=>rankCustomers([customer]));
console.log('Real delivered sorting, immutability, empty and invalid inputs verified.');
"""
result = subprocess.run(['docker', 'exec', 'work-workbench-harness-runner-1', 'node', '--input-type=module', '-e', program, task['id'], assertions], capture_output=True, timeout=30)
check('delivered implementation satisfies independent spot checks under isolated UID', result.returncode == 0)

# Re-run original six-test gates against existing actual deliveries, no extra model invocation.
program = r"""
import {DatabaseSync} from 'node:sqlite';
import {mkdir,writeFile,readFile,chown,chmod} from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {scenarios} from './scenarios.mjs';
import {testOutcome} from './verification.mjs';
const db=new DatabaseSync('/state/control/tasks.sqlite');
const rows=db.prepare('select payload from runs order by rowid desc').all().map(r=>JSON.parse(r.payload));
const results=[];
for(const scenario of scenarios){
  const run=rows.find(r=>r.scenarioId===scenario.id&&['review','accepted'].includes(r.status));
  if(!run)throw Error('Missing completed demo');
  const dir='/state/verify/'+randomUUID();await mkdir(dir,{mode:0o700});
  await writeFile(dir+'/'+scenario.file,run.after);
  await writeFile(dir+'/'+scenario.testFile,await readFile('/app/scenarios/'+scenario.id+'/'+scenario.testFile));
  for(const path of [dir,dir+'/'+scenario.file,dir+'/'+scenario.testFile]){await chown(path,run.uid,run.uid);await chmod(path,path===dir?0o700:0o600)}
  const p=spawnSync('setpriv',['--reuid='+run.uid,'--regid='+run.uid,'--clear-groups','--no-new-privs','--bounding-set=-all','node','--test','--test-reporter=tap',scenario.testFile],{cwd:dir,env:{PATH:'/usr/local/bin:/usr/bin:/bin',HOME:dir},timeout:20000,encoding:'utf8'});
  const outcome=testOutcome({code:p.status,text:p.stdout+p.stderr},{expectedTests:scenario.expectedTests});
  results.push({scenario:scenario.id,ok:outcome.ok,passed:outcome.passed});
}
console.log(JSON.stringify(results));process.exit(results.every(r=>r.ok)?0:1);
"""
result = subprocess.run(['docker', 'exec', 'work-workbench-harness-runner-1', 'node', '--input-type=module', '-e', program], capture_output=True, timeout=50)
check('both original example verification gates still pass 6/6', result.returncode == 0)

(ROOT / '.runtime/harness-dispatch-boundaries.json').write_text(json.dumps({'taskId': task['id'], 'checks': checks}, ensure_ascii=False, indent=2), 'utf8')
print('PASS', len(checks), 'custom boundary and deliverable checks')
