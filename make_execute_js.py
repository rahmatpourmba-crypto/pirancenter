with open(r'C:\Users\Admin\Desktop\PiranCenter\worker_final.js', 'r', encoding='utf-8') as f:
    worker_code = f.read()

import json
execute_js = f"""async () => {{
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

with open(r'C:\Users\Admin\Desktop\PiranCenter\execute_call.js', 'w', encoding='utf-8') as f:
    f.write(execute_js)

print("execute_call.js created! Size:", len(execute_js))
