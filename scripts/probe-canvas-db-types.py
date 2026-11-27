exec(open(__file__.replace('probe-canvas-db-types.py','probe-canvas-db.py'),encoding='utf8').read().split("for name in ['Query'")[0])
for name in ['SQLContextInfo','AsyncTaskInfo','SQLExecuteInfo','SQLQueryResult','SQLResultSet']:
 print(json.dumps(n.gql('{__type(name:'+json.dumps(name)+'){fields{name type{kind name ofType{kind name}}}}}')))
