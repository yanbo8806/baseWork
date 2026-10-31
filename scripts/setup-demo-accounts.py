"""Create local demo credentials through native APIs; passwords are never committed."""
from pathlib import Path
import json
import secrets
import string
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / ".runtime/demo-accounts.json"
BASE = "http://localhost:8080/admin-api"
headers = {"Content-Type": "application/json", "tenant-id": "1"}


def api(path, data=None, method=None, allow_failure=False):
    body = None if data is None else json.dumps(data, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(BASE + path, data=body, headers=headers, method=method)
    try:
        response = urllib.request.urlopen(request, timeout=45)
    except urllib.error.HTTPError as e:
        response = e
    result = json.load(response)
    if result.get("code") != 0 and not allow_failure:
        raise RuntimeError(f"{path}: {result.get('msg')}")
    return result if allow_failure else result["data"]


def password():
    return "Wk!" + "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(11))


if FILE.exists():
    accounts = json.loads(FILE.read_text("utf-8"))
    login = api("/system/auth/login", {"username": "admin", "password": accounts["admin"]["password"]}, allow_failure=True)
    if login.get("code") != 0:
        raise SystemExit("Saved administrator credentials no longer work. Update .runtime/demo-accounts.json with the new password; existing accounts were not reset.")
    session = login["data"]
else:
    session = api("/system/auth/login", {"username": "admin", "password": "admin123"})
    accounts = {"tenant": "Work演示企业", "url": "http://localhost:8080", "tenantId": 1,
                "admin": {"username": "admin", "password": password()},
                "demo": {"username": "workdemo", "password": password()}}
    FILE.parent.mkdir(exist_ok=True)
    # Write the recovery record before changing the password.
    FILE.write_text(json.dumps(accounts, ensure_ascii=False, indent=2), encoding="utf-8")
    headers["Authorization"] = "Bearer " + session["accessToken"]
    api("/system/user/profile/update-password", {"oldPassword":"admin123", "newPassword":accounts["admin"]["password"]}, method="PUT")
    session = api("/system/auth/login", {"username":"admin", "password":accounts["admin"]["password"]})

headers["Authorization"] = "Bearer " + session["accessToken"]
(ROOT/".runtime/work-session.json").write_text(json.dumps(session), encoding="utf-8")
users = api("/system/user/page?username=workdemo&pageNo=1&pageSize=10")["list"]
if not any(u["username"] == "workdemo" for u in users):
    user_id = api("/system/user/create", {"username":"workdemo", "nickname":"演示业务员", "password":accounts["demo"]["password"],
                   "deptId":104, "postIds":[], "email":"demo@example.invalid", "sex":0, "remark":"Work 演示业务账号"})
    roles = api("/system/role/page?pageNo=1&pageSize=100")["list"]
    role = next((r for r in roles if r["code"] == "work_demo"), None)
    role_id = role["id"] if role else api("/system/role/create", {"name":"演示业务员", "code":"work_demo", "sort":10, "status":0, "remark":"客户、商机、跟进、产品、订单与个人经营数据"})
    menus = api("/system/menu/list")
    # Use the verified menu hierarchy; omit administrator-only screens and destructive actions.
    allowed = {480,597,910002,910003,920100,920101,920102,920200,920201,920202,920203,920300,920301,920302}
    children = {m["id"]:m for m in menus}
    changed = True
    while changed:
        changed = False
        for m in menus:
            if m["parentId"] in allowed and m["id"] not in allowed:
                permission = m.get("permission") or ""
                if any(x in permission for x in [":delete", ":export", "config:"]):
                    continue
                allowed.add(m["id"])
                changed = True
    # Brand editing is deployment-wide and intentionally absent from the business role.
    api("/system/permission/assign-role-menu", {"roleId":role_id, "menuIds":sorted(allowed)})
    api("/system/permission/assign-role-data-scope", {"roleId":role_id, "dataScope":5, "dataScopeDeptIds":[]})
    api("/system/permission/assign-user-role", {"userId":user_id, "roleIds":[role_id]})
    accounts["demo"]["userId"] = user_id
    accounts["demo"]["roleId"] = role_id
    FILE.write_text(json.dumps(accounts, ensure_ascii=False, indent=2), encoding="utf-8")
print("Administrator and business demo accounts are ready. Credentials: .runtime/demo-accounts.json")
