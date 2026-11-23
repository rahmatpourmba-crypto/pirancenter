import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]

ns = "47dc6d8ac6b149afaa29a466781f219f"

for pair in [(0, 1), (2, 3), (4, 5), (6, 7)]:
    i, j = pair
    batch = [
        {"key": f"c{i}", "value": chunks[i]},
        {"key": f"c{j}", "value": chunks[j]}
    ]
    code = f"""async () => {{
  const ns = "{ns}";
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/bulk`,
    headers: {{ "Content-Type": "application/json" }},
    body: JSON.stringify({json.dumps(batch, ensure_ascii=False)})
  }});
}}"""
    p = f"C:/Users/Admin/Desktop/PiranCenter/bulk_{i}_{j}.js"
    with open(p, "w", encoding="utf-8") as out:
        out.write(code)
    print(f"bulk_{i}_{j}.js written, len: {len(code)}")
