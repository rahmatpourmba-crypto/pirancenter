# -*- coding: utf-8 -*-
import os, json

ns = '47dc6d8ac6b149afaa29a466781f219f'
base = r'C:\Users\Admin\Desktop\PiranCenter'

with open(os.path.join(base, 'index_bundled.html'), 'r', encoding='utf-8') as f:
    html = f.read()

num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]

pairs = [(0, 1), (2, 3), (4, 5), (6, 7)]
for idx, (a, b) in enumerate(pairs):
    b_a = json.dumps(chunks[a], ensure_ascii=False)
    b_b = json.dumps(chunks[b], ensure_ascii=False)
    code = f"""async () => {{
  const resA = await cloudflare.request({{
    method: 'PUT',
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/c{a}`,
    body: {b_a},
    headers: {{ 'Content-Type': 'text/html; charset=utf-8' }}
  }});
  const resB = await cloudflare.request({{
    method: 'PUT',
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/c{b}`,
    body: {b_b},
    headers: {{ 'Content-Type': 'text/html; charset=utf-8' }}
  }});
  return {{ success: true, c{a}: resA.success, c{b}: resB.success }};
}}"""
    with open(os.path.join(base, f'pair_{a}_{b}.js'), 'w', encoding='utf-8') as out:
        out.write(code)
    print(f'pair_{a}_{b}.js written, size: {len(code.encode("utf-8"))}')
