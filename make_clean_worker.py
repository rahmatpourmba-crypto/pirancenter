import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Let's split html into 4 readable string parts
n = 4
chunk_len = len(html) // n + 1
parts = [html[i:i+chunk_len] for i in range(0, len(html), chunk_len)]

print("Number of parts:", len(parts))
for i, p in enumerate(parts):
    print(f"Part {i} length: {len(p)}")

# Build worker.js with plain string concatenation
worker_code = "export default {\n  async fetch(request) {\n"
for i, p in enumerate(parts):
    worker_code += f"    const p{i} = {json.dumps(p)};\n"

worker_code += "    const html = " + " + ".join(f"p{i}" for i in range(len(parts))) + ";\n"
worker_code += """    return new Response(html, {
      headers: {
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=120'
      }
    });
  }
};
"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\worker_clean.js', 'w', encoding='utf-8') as f:
    f.write(worker_code)

print("worker_clean.js written, size:", len(worker_code))
