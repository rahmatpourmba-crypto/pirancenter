import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\p0.txt', 'r', encoding='utf-8') as f:
    p0 = f.read()

code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/p0`,
    body: {json.dumps(p0)},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\put_p0.js', 'w', encoding='utf-8') as f:
    f.write(code)

print("put_p0.js written, size:", len(code))
