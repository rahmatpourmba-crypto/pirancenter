import re, json, base64, gzip

with open(r'C:\Users\Admin\Desktop\PiranCenter\execute_call.js', 'r', encoding='utf-8') as f:
    text = f.read()

m = re.search(r'const b64 = \\"(.*?)\\"', text)
if m:
    b64_str = m.group(1)
    print("b64 length in execute_call.js:", len(b64_str))
    try:
        raw = base64.b64decode(b64_str)
        decomp = gzip.decompress(raw).decode('utf-8')
        print("SUCCESSFULLY DECOMPRESSED!")
        print("Decompressed length:", len(decomp))
        print("Has card-to-card:", 'کارت به کارت' in decomp)
        print("Has bottom-bar:", 'mobile-bottom-bar' in decomp)
    except Exception as e:
        print("FAILED:", e)
else:
    print("Regex match failed")
