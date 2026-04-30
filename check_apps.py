import requests

BASE_URL = "http://124.222.103.154:81/api/v1"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsInVzZXJfaWQiOjEsImlzX2FkbWluIjp0cnVlLCJleHAiOjE3NzcyODk4NTh9.OnW5aqdkS5khjftoh_BjtI8s2FQqRPqQcV1kQaver1I"

r = requests.get(f"{BASE_URL}/admin/apps", params={"token": TOKEN})
apps = r.json()['data']

print(f"共有 {len(apps)} 个应用\n")
for i, app in enumerate(apps):
    has_key = bool(app.get('rsa_public_key'))
    print(f"{i+1}. {app['name']} (ID: {app['app_id']})")
    print(f"   有公钥: {'✅ 是' if has_key else '❌ 否'}")
    if has_key:
        print(f"   公钥长度: {len(app['rsa_public_key'])} 字符")
    print()
