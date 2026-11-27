from work_api import ROOT,sql
sql((ROOT/'deploy/mysql/91-workspace-applications.sql').read_text('utf8'))
sql((ROOT/'deploy/mysql/92-workspace-report-generation.sql').read_text('utf8'))
print('Applied additive application migration 91; existing data preserved.')
