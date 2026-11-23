import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js', 'r', encoding='utf-8') as f:
    text = f.read()

n = len(text)
p1 = n // 3
p2 = 2 * n // 3

chunks = [text[:p1], text[p1:p2], text[p2:]]

for i, chunk in enumerate(chunks):
    s = 'async () => {\n  return await cloudflare.request({\n    method: "PUT",\n    path: `/accounts/${accountId}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/w' + str(i) + '`,\n    body: ' + json.dumps(chunk) + '\n  });\n}'
    with open(f'C:/Users/Admin/Desktop/PiranCenter/put_w{i}.js', 'w', encoding='utf-8') as f:
        f.write(s)
    print(f'w{i}: {len(chunk)} chars, script: {len(s)} bytes')
