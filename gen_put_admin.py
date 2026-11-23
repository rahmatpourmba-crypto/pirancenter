# -*- coding: utf-8 -*-
import json
import os

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

with open(os.path.join(base_dir, "a0.txt"), "r", encoding="utf-8") as f:
    a0 = f.read()

with open(os.path.join(base_dir, "a1.txt"), "r", encoding="utf-8") as f:
    a1 = f.read()

put_a0 = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/a0`,
    body: {json.dumps(a0)},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""

put_a1 = f"""async () => {{
  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/a1`,
    body: {json.dumps(a1)},
    headers: {{ "Content-Type": "text/html; charset=utf-8" }}
  }});
}}"""

with open(os.path.join(base_dir, "put_a0.js"), "w", encoding="utf-8") as f:
    f.write(put_a0)

with open(os.path.join(base_dir, "put_a1.js"), "w", encoding="utf-8") as f:
    f.write(put_a1)

print("put_a0.js and put_a1.js created successfully!")
