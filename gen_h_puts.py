# -*- coding: utf-8 -*-
import json

ns = '47dc6d8ac6b149afaa29a466781f219f'

for i in range(4):
    with open(rf'C:\Users\Admin\Desktop\PiranCenter\h{i}.txt', 'r', encoding='utf-8') as f:
        data = f.read()
    body_json = json.dumps(data, ensure_ascii=False)
    code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/h{i}`,
    body: {body_json},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""
    with open(rf'C:\Users\Admin\Desktop\PiranCenter\put_h{i}.js', 'w', encoding='utf-8') as out:
        out.write(code)
    print(f'put_h{i}.js written, len: {len(code)}')

for i in range(3):
    with open(rf'C:\Users\Admin\Desktop\PiranCenter\qr{i}.txt', 'r', encoding='utf-8') as f:
        data = f.read()
    code = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/{ns}/values/qr{i}`,
    body: "{data}",
    headers: {{ "Content-Type": "text/plain; charset=utf-8" }}
  }});
}}"""
    with open(rf'C:\Users\Admin\Desktop\PiranCenter\put_qr{i}.js', 'w', encoding='utf-8') as out:
        out.write(code)
    print(f'put_qr{i}.js written, len: {len(code)}')
