with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

n = 4
chunk_len = len(html) // n + 1
parts = [html[i:i+chunk_len] for i in range(0, len(html), chunk_len)]

for i, p in enumerate(parts):
    with open(f'C:/Users/Admin/Desktop/PiranCenter/p{i}.txt', 'w', encoding='utf-8') as pf:
        pf.write(p)
    print(f"p{i}.txt written, len: {len(p)}")
