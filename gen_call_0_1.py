import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\c0.json', 'r', encoding='utf-8') as f:
    c0 = f.read()
with open(r'C:\Users\Admin\Desktop\PiranCenter\c1.json', 'r', encoding='utf-8') as f:
    c1 = f.read()

code = f"""async () => {{
  const ns = "47dc6d8ac6b149afaa29a466781f219f";
  await Promise.all([
    cloudflare.request({{
      method: "PUT",
      path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/values/c0`,
      body: {c0},
      headers: {{ "Content-Type": "text/html; charset=utf-8" }}
    }}),
    cloudflare.request({{
      method: "PUT",
      path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/values/c1`,
      body: {c1},
      headers: {{ "Content-Type": "text/html; charset=utf-8" }}
    }})
  ]);
  return "c0 and c1 uploaded successfully";
}}"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\call_0_1.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("call_0_1.js written, size:", len(code))
