import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]

ns = "47dc6d8ac6b149afaa29a466781f219f"

for pair in [(0, 1), (2, 3), (4, 5), (6, 7)]:
    i, j = pair
    c_i = json.dumps(chunks[i], ensure_ascii=False)
    c_j = json.dumps(chunks[j], ensure_ascii=False)
    code = f"""async () => {{
  const ns = "{ns}";
  await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/values/c{i}`,
    body: {c_i},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/values/c{j}`,
    body: {c_j},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""
    p = f"C:/Users/Admin/Desktop/PiranCenter/pair_{i}_{j}.js"
    with open(p, "w", encoding="utf-8") as out:
        out.write(code)
    print(f"pair_{i}_{j}.js written, len: {len(code)}")
