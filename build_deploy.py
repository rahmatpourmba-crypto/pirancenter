import json

with open(r'C:\Users\Admin\Desktop\PiranCenter\worker_d1_full.js', 'r', encoding='utf-8') as f:
    worker_code = f.read()

prefix = """async () => {
  const metadata = {"main_module": "worker.js", "bindings": [{"type": "kv_namespace", "name": "PIRANCENTER_KV", "namespace_id": "47dc6d8ac6b149afaa29a466781f219f"}, {"type": "d1", "name": "DB", "id": "66e6bd30-1c50-4419-9da9-cd4681261f3c"}]};
  const workerCode = """

suffix = """;

  const boundary = "----CloudflareWorkerBoundary" + Date.now();
  let body = "";
  body += `--${boundary}\\r\\n`;
  body += `Content-Disposition: form-data; name="metadata"\\r\\n`;
  body += `Content-Type: application/json\\r\\n\\r\\n`;
  body += JSON.stringify(metadata) + "\\r\\n";
  body += `--${boundary}\\r\\n`;
  body += `Content-Disposition: form-data; name="worker.js"; filename="worker.js"\\r\\n`;
  body += `Content-Type: application/javascript+module\\r\\n\\r\\n`;
  body += workerCode + "\\r\\n";
  body += `--${boundary}--\\r\\n`;

  return await cloudflare.request({
    method: "PUT",
    path: `/accounts/${accountId}/workers/scripts/pirancenter`,
    headers: {
      "Content-Type": `multipart/form-data; boundary=${boundary}`
    },
    body: body
  });
}"""

full_code = prefix + json.dumps(worker_code) + suffix
with open(r'C:\Users\Admin\Desktop\PiranCenter\deploy_d1_full.js', 'w', encoding='utf-8') as f:
    f.write(full_code)

print("Generated deploy_d1_full.js successfully. Total size:", len(full_code))
