import json

with open('C:/Users/Admin/Desktop/PiranCenter/index_bundled.html', 'r', encoding='utf-8') as f:
    html = f.read()

print('HTML length:', len(html))
print('Contains card-to-card:', 'کارت به کارت' in html)
print('Contains mobile-bottom-bar:', 'mobile-bottom-bar' in html)

# We can encode html safely as a json string in JS!
# const html = JSON.parse("...");
json_str = json.dumps(html)

worker_code = f"""export default {{
  async fetch(request) {{
    const html = {json_str};
    return new Response(html, {{
      headers: {{
        'Content-Type': 'text/html; charset=utf-8',
        'Cache-Control': 'public, max-age=120'
      }}
    }});
  }}
}};
"""

with open('C:/Users/Admin/Desktop/PiranCenter/worker_direct.js', 'w', encoding='utf-8') as f:
    f.write(worker_code)

print("worker_direct.js created, size:", len(worker_code))

# Also create execute_direct.js for cloudflare MCP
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

with open('C:/Users/Admin/Desktop/PiranCenter/execute_direct.js', 'w', encoding='utf-8') as f:
    f.write(execute_code)

print("execute_direct.js created, size:", len(execute_code))
