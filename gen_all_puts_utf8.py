import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]

ns = "47dc6d8ac6b149afaa29a466781f219f"

for i, c in enumerate(chunks):
    # Using ensure_ascii=False keeps actual Persian characters
    body_json = json.dumps(c, ensure_ascii=False)
    code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/c{i}`,
    body: {body_json},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""
    with open(f'C:/Users/Admin/Desktop/PiranCenter/put_c{i}.js', 'w', encoding='utf-8') as out:
        out.write(code)
    print(f"put_c{i}.js written, len: {len(code)}")
