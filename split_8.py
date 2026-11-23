import os, json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

num_chunks = 8
chunk_size = (len(html) + num_chunks - 1) // num_chunks
chunks = [html[i:i+chunk_size] for i in range(0, len(html), chunk_size)]

print(f"Total HTML len: {len(html)}, Num chunks: {len(chunks)}")
for i, c in enumerate(chunks):
    p = f'C:/Users/Admin/Desktop/PiranCenter/c{i}.json'
    with open(p, 'w', encoding='utf-8') as out:
        out.write(json.dumps(c))
    print(f"c{i}.json written: {len(c)} chars")
