"""Bind native chart/SQL row filters and cache keys to the current Work authorization."""
import base64,json,hashlib
from contextvars import ContextVar
from types import SimpleNamespace
from flask import request, has_request_context
from superset.security import SupersetSecurityManager

_scope_context = ContextVar('work_scope', default=None)

def bind_scope():
    # Only the gateway-authenticated outer request can establish this context.
    value = decode_scope()
    request.environ['work.scope_token'] = _scope_context.set(value)

def release_scope(error=None):
    token = request.environ.pop('work.scope_token', None)
    if token is not None:
        _scope_context.reset(token)

def decode_scope():
    raw=request.headers.get('X-Work-Data-Scope','')
    if not raw or len(raw)>40000:raise ValueError('Work data scope missing')
    value=json.loads(base64.urlsafe_b64decode(raw+'='*(-len(raw)%4)))
    if request.headers.get('X-Work-User')!='work_'+str(value['tenant'])+'_'+str(value['user']):raise ValueError('Work identity mismatch')
    if not isinstance(value.get('apps'),dict) or any(v not in ('ALL','OWN','DEPT') for v in value['apps'].values()):raise ValueError('Invalid Work scope')
    if not isinstance(value.get('departmentUsers',[]),list) or any(type(v) is not int or v<=0 for v in value.get('departmentUsers',[])):raise ValueError('Invalid department scope')
    return value

def scope():
    if has_request_context() and request.headers.get('X-Work-Data-Scope'):
        return decode_scope()
    inherited = _scope_context.get()
    if inherited is not None:
        # Synchronous SQL Lab creates a nested test_request_context without headers.
        # ContextVar survives that context but never crosses requests/worker jobs.
        from flask_login import current_user
        if current_user.is_authenticated and current_user.username != 'work_'+str(inherited['tenant'])+'_'+str(inherited['user']):
            raise ValueError('Work execution identity mismatch')
        return inherited
    # Non-browser metadata tasks see no business rows; SELECT column descriptions still work.
    if not has_request_context():return {'tenant':int(__import__('os').environ.get('WORK_TOOL_TENANT','1')),'user':0,'apps':{},'forms':[],'admin':False}
    raise ValueError('Work data scope missing')

def literal(v):
    import re
    if not re.fullmatch(r'[a-f0-9-]{36}',str(v)):raise ValueError('Invalid scope id')
    return "'"+v+"'"

def clause(table):
    s=scope();user=int(s['user']);tenant=int(s['tenant'])
    if table=='survey_summary':
        return 'id IN ('+','.join(literal(i) for i in s['forms'])+')' if s['forms'] else '1=0'
    if table in ('project_ledger','business_records','composition_records','composition_checks','composition_flows'):
        allowed=['(app_id='+literal(app)+('' if mode=='ALL' else ' AND owner_id IN ('+','.join(str(v) for v in s.get('departmentUsers',[]))+')' if mode=='DEPT' and s.get('departmentUsers') else ' AND 1=0' if mode=='DEPT' else ' AND owner_id='+str(user))+')' for app,mode in s['apps'].items()]
        return 'tenant_id='+str(tenant)+' AND ('+(' OR '.join(allowed) if allowed else '1=0')+')'
    return None

class WorkSecurityManager(SupersetSecurityManager):
    def get_rls_filters(self,table):
        filters=list(super().get_rls_filters(table))
        value=clause(table.table_name) if getattr(table,'schema',None)=='work_projects' else None
        if value:filters.append(SimpleNamespace(id=-700001,group_key='work_scope',clause=value))
        return filters
    def get_rls_cache_key(self,table):
        # Scope fingerprint segregates query caches even for SQL datasets or changed grants.
        return super().get_rls_cache_key(table)+['work:'+hashlib.sha256(json.dumps(scope(),sort_keys=True).encode()).hexdigest()]

def mutate_sql(sql,**kwargs):
    import sqlglot
    from sqlglot import exp
    from sqlglot.optimizer.scope import traverse_scope
    database=kwargs.get('database')
    if database is None or database.database_name!='Work 项目分析库':return sql
    tree=sqlglot.parse_one(sql,read='mysql')
    if not isinstance(tree,(exp.Select,exp.Union)):raise ValueError('Analysis database accepts read queries only')
    # Include virtual datasets and SQL Lab. Scope traversal distinguishes CTEs from physical tables.
    for query_scope in list(traverse_scope(tree)):
        for alias,(_,source) in list(query_scope.selected_sources.items()):
            if not isinstance(source,exp.Table):continue
            name=source.name
            if source.db and source.db!='work_projects':raise ValueError('Unshared analysis schema')
            restriction=clause(name)
            if restriction is None:
                # Dedicated schema contains only reviewed exports; reject unregistered raw tables.
                raise ValueError('Dataset is not shared through Work')
            physical=source.copy();physical.set('alias',None)
            filtered=exp.select('*').from_(physical).where(sqlglot.parse_one(restriction,read='mysql')).subquery(alias)
            source.replace(filtered)
    return tree.sql(dialect='mysql')
