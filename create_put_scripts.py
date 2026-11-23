import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\w0.txt', 'r', encoding='utf-8') as f:
    w0 = f.read()

with open(r'C:\Users\Admin\Desktop\PiranCenter\w1.txt', 'r', encoding='utf-8') as f:
    w1 = f.read()

s0 = 'async () => {\n  return await cloudflare.request({\n    method: "PUT",\n    path: `/accounts/${accountId}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/w0`,\n    body: ' + json.dumps(w0) + '\n  });\n}'
with open(r'C:\Users\Admin\Desktop\PiranCenter\put_w0.js', 'w', encoding='utf-8') as f:
    f.write(s0)

s1 = 'async () => {\n  return await cloudflare.request({\n    method: "PUT",\n    path: `/accounts/${accountId}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/w1`,\n    body: ' + json.dumps(w1) + '\n  });\n}'
with open(r'C:\Users\Admin\Desktop\PiranCenter\put_w1.js', 'w', encoding='utf-8') as f:
    f.write(s1)

print("Generated put_w0.js and put_w1.js successfully.")
