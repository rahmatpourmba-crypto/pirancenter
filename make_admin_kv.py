import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\admin.html', 'r', encoding='utf-8') as f:
    html = f.read()

mid = len(html) // 2
a0 = html[:mid]
a1 = html[mid:]

ns = "47dc6d8ac6b149afaa29a466781f219f"

code0 = f"""async () => {{
  const ns = "{ns}";
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/values/a0`,
    body: {json.dumps(a0, ensure_ascii=False)},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""

code1 = f"""async () => {{
  const ns = "{ns}";
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/values/a1`,
    body: {json.dumps(a1, ensure_ascii=False)},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\put_a0.js', 'w', encoding='utf-8') as out:
    out.write(code0)

with open(r'C:\Users\Admin\Desktop\PiranCenter\put_a1.js', 'w', encoding='utf-8') as out:
    out.write(code1)

print("put_a0.js size:", len(code0), "put_a1.js size:", len(code1))
