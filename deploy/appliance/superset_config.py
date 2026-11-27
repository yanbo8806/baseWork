"""Only reachable through Work's per-request authenticated, header-overwriting gateway."""
import os
import pymysql
pymysql.install_as_MySQLdb()
from urllib.parse import quote_plus
from flask_appbuilder.security.manager import AUTH_REMOTE_USER
SECRET_KEY = os.environ["WORK_BI_SECRET"]
SQLALCHEMY_DATABASE_URI = "mysql+pymysql://work_bi:" + quote_plus(os.environ["WORK_BI_DB_PASSWORD"]) + "@project-db/work_bi_metadata?charset=utf8mb4"
AUTH_TYPE = AUTH_REMOTE_USER
AUTH_USER_REGISTRATION = True
AUTH_USER_REGISTRATION_ROLE = "Gamma"
RECAPTCHA_PUBLIC_KEY = ""
WTF_CSRF_ENABLED = True
ENABLE_PROXY_FIX = False
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_PATH = "/workspace/bi"
APP_NAME = "Work 数据分析"
LANGUAGES = {"zh": {"flag": "cn", "name": "中文"}, "en": {"flag": "us", "name": "English"}}
BABEL_DEFAULT_LOCALE = "zh"
APP_ICON = "/branding/assets/work-logo.svg"
APP_ICON_WIDTH = 38
APP_ICON_ALT = "Work 数据分析"
LOGO_TARGET_PATH = "/workspace/bi/superset/welcome/"
FAVICONS = [{"href": "/branding/assets/work-logo.svg", "type": "image/svg+xml"}]
from copy import deepcopy
from superset.config import THEME_DEFAULT as BASE_THEME, THEME_DARK as BASE_DARK_THEME
THEME_DEFAULT = deepcopy(BASE_THEME)
THEME_DEFAULT["token"].update({"brandAppName": APP_NAME, "brandLogoAlt": APP_ICON_ALT, "brandLogoUrl": APP_ICON, "brandLogoHref": LOGO_TARGET_PATH, "brandLogoHeight": "34px", "colorPrimary": "#2563eb", "colorLink": "#2563eb", "fontFamily": '"Microsoft YaHei", "Noto Sans SC", Arial, sans-serif'})
THEME_DARK = deepcopy(BASE_DARK_THEME)
if THEME_DARK:
    THEME_DARK["token"].update(THEME_DEFAULT["token"])
TALISMAN_ENABLED = False
PREVENT_UNSAFE_DB_CONNECTIONS = True
FEATURE_FLAGS = {"EMBEDDED_SUPERSET": True, "ENABLE_TEMPLATE_PROCESSING": False}
SQL_MAX_ROW = 10000
SQLLAB_TIMEOUT = 60
SQLLAB_ASYNC_TIME_LIMIT_SEC = 120
SUPERSET_WEBSERVER_TIMEOUT = 120
from work_security import WorkSecurityManager, mutate_sql, bind_scope, release_scope
CUSTOM_SECURITY_MANAGER = WorkSecurityManager
SQL_QUERY_MUTATOR = mutate_sql
# Chart result caches include the dynamic Work scope; no cross-user result reuse.
DATA_CACHE_CONFIG = {"CACHE_TYPE": "NullCache"}
def FLASK_APP_MUTATOR(app):
    from flask import request, abort, session
    from flask_login import current_user, login_user
    app.teardown_request(release_scope)
    @app.before_request
    def work_identity():
        if request.path.endswith('/health'):
            return None
        # This edition follows the Work workspace's Chinese UI, including old sessions.
        session['locale'] = 'zh'
        identity = request.headers.get("X-Work-User", "")
        import re
        if not re.fullmatch(r"work_" + os.environ.get("WORK_TOOL_TENANT", "1") + r"_\d+", identity):
            abort(401)
        from superset import db
        role_names = {"ADMIN": ["Admin"], "AUTHOR": ["Alpha", "sql_lab"], "VIEWER": ["Gamma", "WorkDataViewer"]}.get(request.headers.get("X-Work-Bi-Role"))
        if not role_names:
            abort(403)
        # Viewers query authorized chart data; SQL and connection administration remain author operations.
        if request.headers.get("X-Work-Bi-Role") == "VIEWER" and any(segment in request.path for segment in ("/api/v1/database", "/api/v1/sqllab", "/superset/sqllab", "/superset/sql_json", "/superset/extra_table_metadata", "/superset/select_star")):
            abort(403)
        sm = app.appbuilder.sm
        user = sm.find_user(username=identity)
        if not user:
            user = sm.auth_user_remote_user(identity)
        if not user:
            abort(403)
        roles = [sm.find_role(name) for name in role_names]
        if any(role is None for role in roles):
            abort(403)
        if {role.name for role in user.roles} != set(role_names):
            user.roles = roles
            db.session.commit()
        if not current_user.is_authenticated or current_user.username != identity:
            login_user(user, remember=False)
        try:
            bind_scope()
        except (ValueError, KeyError, TypeError):
            abort(403)
