import {DatabaseSync} from 'node:sqlite'
import {mkdirSync,chmodSync} from 'node:fs'
import {dirname} from 'node:path'
import {latestAssignment} from './dist/core/index.mjs'

export class Store {
  constructor(file){
    mkdirSync(dirname(file),{recursive:true,mode:0o700});chmodSync(dirname(file),0o700)
    this.db=new DatabaseSync(file)
    this.db.exec('PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=3000;')
    this.db.exec('CREATE TABLE IF NOT EXISTS domain(scope TEXT NOT NULL,kind TEXT NOT NULL,id TEXT NOT NULL,value TEXT NOT NULL,PRIMARY KEY(scope,kind,id));'+
      'CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,tenant INTEGER NOT NULL,user INTEGER NOT NULL,request_key TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(tenant,user,request_key));'+
      'CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY AUTOINCREMENT,run_id TEXT NOT NULL,payload TEXT NOT NULL);'+
      'CREATE INDEX IF NOT EXISTS events_run ON events(run_id,id);')
  }
  runs(){return this.db.prepare('SELECT payload FROM runs ORDER BY rowid DESC').all().map(x=>JSON.parse(x.payload))}
  run(id){const row=this.db.prepare('SELECT payload FROM runs WHERE id=?').get(id);return row?JSON.parse(row.payload):undefined}
  save(run){this.db.prepare('INSERT INTO runs(id,tenant,user,request_key,payload) VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET payload=excluded.payload').run(run.id,run.tenantId,run.userId,run.requestKey,JSON.stringify(run))}
  event(id,payload){this.db.prepare('INSERT INTO events(run_id,payload) VALUES(?,?)').run(id,JSON.stringify(payload))}
  events(id){return this.db.prepare('SELECT id,payload FROM events WHERE run_id=? ORDER BY id LIMIT 1200').all(id).map(x=>({id:x.id,...JSON.parse(x.payload)}))}
  repository(scope){
    const get=(kind,id)=>{const r=this.db.prepare('SELECT value FROM domain WHERE scope=? AND kind=? AND id=?').get(scope,kind,id);return r?JSON.parse(r.value):undefined}
    const save=(kind,id,value)=>this.db.prepare('INSERT INTO domain(scope,kind,id,value) VALUES(?,?,?,?) ON CONFLICT(scope,kind,id) DO UPDATE SET value=excluded.value').run(scope,kind,id,JSON.stringify(value))
    const list=kind=>this.db.prepare('SELECT value FROM domain WHERE scope=? AND kind=? ORDER BY rowid').all(scope,kind).map(x=>JSON.parse(x.value))
    return {
      atomic:work=>{this.db.exec('SAVEPOINT domain_command');try{const value=work();this.db.exec('RELEASE domain_command');return value}catch(e){this.db.exec('ROLLBACK TO domain_command; RELEASE domain_command');throw e}},
      triggers:{get:id=>get('trigger',id),save:t=>save('trigger',t.id,t),disposition:id=>get('disposition',id),saveDisposition:(id,d)=>save('disposition',id,d)},
      threads:{get:id=>get('thread',id),save:t=>save('thread',t.key,t),list:()=>list('thread'),active:()=>list('thread').filter(t=>t.pending.length||t.evaluating)},
      tickets:{get:id=>get('ticket',id),save:t=>save('ticket',t.id,t),list:()=>list('ticket').reverse(),open:()=>list('ticket').filter(t=>!t.ended),active:()=>list('ticket').filter(t=>t.undelivered.length||['pending','running'].includes(latestAssignment(t)?.state))},
      decisions:{get:id=>get('decision',id),save:d=>save('decision',d.id,d),byThread:id=>list('decision').filter(d=>d.threadKey===id)}
    }
  }
}
