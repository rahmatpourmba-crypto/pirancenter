import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\qr_b64.txt', 'r', encoding='utf-8') as f:
    text = f.read()

n = len(text)
k = 4
step = n // k
chunks = [text[i*step : (i+1)*step if i < k-1 else n] for i in range(k)]

for i, chunk in enumerate(chunks):
    s = 'async () => {\n  return await cloudflare.request({\n    method: "PUT",\n    path: `/accounts/${accountId}/storage/kv/namespaces/47dc6d8ac6b149afaa29a466781f219f/values/qr' + str(i) + '`,\n    body: ' + json.dumps(chunk) + '\n  });\n}'
    with open(f'C:/Users/Admin/Desktop/PiranCenter/put_user_qr{i}.js', 'w', encoding='utf-8') as f:
        f.write(s)
    print(f'qr{i}: {len(chunk)} chars, script: {len(s)} bytes')
