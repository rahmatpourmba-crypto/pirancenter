import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

worker_js = "export default { async fetch(request) { return new Response(" + json.dumps(html) + ", { headers: { 'Content-Type': 'text/html; charset=utf-8' } }); } };"

print("Worker JS length:", len(worker_js))

script = f"""async () => {{
  const workerCode = {json.dumps(worker_js)};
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

with open(r'C:\Users\Admin\Desktop\PiranCenter\upload_simple.js', 'w', encoding='utf-8') as f:
    f.write(script)

print("upload_simple.js created! Length:", len(script))
