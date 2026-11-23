with open(r'C:\Users\Admin\Desktop\PiranCenter\gz_b64.txt', 'r', encoding='utf-8') as f:
    b64 = f.read().strip()

chunk_size = 4000
chunks = [b64[i:i+chunk_size] for i in range(0, len(b64), chunk_size)]
print("Number of b64 chunks:", len(chunks))

import json
chunks_js = json.dumps(chunks, indent=2)

worker_code = f"""export default {{
  async fetch(request) {{
    const b64Parts = {chunks_js};
    const b64 = b64Parts.join('');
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

with open(r'C:\Users\Admin\Desktop\PiranCenter\worker_chunked.js', 'w', encoding='utf-8') as f:
    f.write(worker_code)

print("worker_chunked.js written, size:", len(worker_code))

execute_code = f"""async () => {{
  const workerCode = {json.dumps(worker_code)};
  const metadata = {{
    main_module: "worker.js",
    compatibility_date: "2024-04-01"
  }};

  const form = new FormData();
  form.append("metadata", new Blob([JSON.stringify(metadata)], {{ type: "application/json" }}));
  form.append("worker.js", new Blob([workerCode], {{ type: "application/javascript+module" }}), "worker.js");

  return await cloudflare.request({{
    method: "PUT",
    path: `/accounts/${{accountId}}/workers/scripts/pirancenter`,
    body: form
  }});
}}"""

with open(r'C:\Users\Admin\Desktop\PiranCenter\execute_chunked.js', 'w', encoding='utf-8') as f:
    f.write(execute_code)

print("execute_chunked.js written, size:", len(execute_code))
