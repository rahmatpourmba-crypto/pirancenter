import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]

bulk_data = []
for i, c in enumerate(chunks):
    bulk_data.append({"key": f"c{i}", "value": c})

code = f"""async () => {{
  const ns = "47dc6d8ac6b149afaa29a466781f219f";
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/${{ns}}/bulk`,
    headers: {{ "Content-Type": "application/json" }},
    body: JSON.stringify({json.dumps(bulk_data, ensure_ascii=False)})
  }});
}}"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\put_bulk.js', 'w', encoding='utf-8') as out:
    out.write(code)

print("put_bulk.js written, size:", len(code))
