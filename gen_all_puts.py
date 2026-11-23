import json

ns = "47dc6d8ac6b149afaa29a466781f219f"

for i in range(8):
    with open(f'C:/Users/Admin/Desktop/PiranCenter/c{i}.json', 'r', encoding='utf-8') as f:
        c = f.read()

    code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/c{i}`,
    body: {c},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""
    with open(f'C:/Users/Admin/Desktop/PiranCenter/put_c{i}.js', 'w', encoding='utf-8') as out:
        out.write(code)
    print(f"put_c{i}.js written, len: {len(code)}")
