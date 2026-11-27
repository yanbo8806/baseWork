"""Publish shared definitions automatically; reuse native datasets without replacing user charts."""
import os,time,runpy,hashlib,json,logging
import pymysql
from superset.app import create_app
from superset import db

def main():
 app=create_app();previous=None
 while True:
  try:
   with pymysql.connect(host='project-db',user='project_analyst',password=os.environ['WORK_PROJECT_DB_READ'],database='work_projects') as c:
    with c.cursor() as q:
     q.execute('SELECT id,name,definition_json,source_json,published_json FROM composition_datasets ORDER BY id');fingerprint=hashlib.sha256(json.dumps(q.fetchall(),default=str,sort_keys=True).encode()).hexdigest()
   if fingerprint!=previous:
    runpy.run_path('/work/configuration/seed_composition_bi.py',run_name='__main__');previous=fingerprint
   with app.app_context():db.session.remove()
  except Exception as error:logging.warning('BI publication pending: %s',type(error).__name__)
  time.sleep(30)

if __name__=='__main__':main()
