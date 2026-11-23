import gzip
import base64

raw = open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'rb').read()
gz = gzip.compress(raw)
b64 = base64.b64encode(gz).decode('utf-8')
print("Gzip b64 length:", len(b64))

with open(r'C:\Users\Admin\Desktop\PiranCenter\gz_b64.txt', 'w') as f:
    f.write(b64)
