with open(r'C:\Users\Admin\Desktop\PiranCenter\execute_call.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
m = re.search(r'const b64 = \\"(.*?)\\"', text)
b64 = m.group(1)
print("b64 length:", len(b64))
print("Does b64 contain 1qL/L+8eZ31:", '1qL/L+8eZ31' in b64)
idx = b64.find('1qL/L+8eZ31')
print("Index:", idx)
if idx != -1:
    print("Before:", b64[max(0, idx-40):idx])
    print("After:", b64[idx:idx+40])
