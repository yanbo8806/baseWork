"""Authorize viewers only for the installed, curated analysis datasets."""
from superset.app import create_app
from superset import db
app=create_app()
with app.app_context():
    from superset.connectors.sqla.models import SqlaTable
    from superset.models.core import Database
    sm=app.appbuilder.sm
    role=sm.find_role('WorkDataViewer') or sm.add_role('WorkDataViewer')
    permissions=[]
    for table in db.session.query(SqlaTable).join(Database).filter(Database.database_name=='Work 项目分析库').all():
        permission=sm.find_permission_view_menu('datasource_access',table.get_perm())
        if permission:permissions.append(permission)
    role.permissions=permissions
    db.session.commit()
    print('Work viewer data grants:',len(permissions))
