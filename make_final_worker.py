with open(r'C:\Users\Admin\Desktop\PiranCenter\gz_b64.txt', 'r') as f:
    gz_b64 = f.read().strip()

worker_js = f"""
export default {{
  async fetch(request) {{
    const b64 = "{gz_b64}";
    const binStr = atob(b64);
    const bytes = new Uint8Array(binStr.length);
    for (let i = 0; i < binStr.length; i++) {{
      bytes[i] = binStr.charCodeAt(i);
    }}

    const stream = new Response(bytes).body.pipeThrough(new DecompressionStream('gzip'));

    return new Response(stream, {{
      headers: {{
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=300'
      }}
    }});
  }}
}};
"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\worker_final.js', 'w', encoding='utf-8') as f:
    f.write(worker_js)

print("worker_final.js updated with DecompressionStream!")
