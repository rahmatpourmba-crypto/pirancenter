#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import base64
import os

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

def get_b64(filename):
    with open(os.path.join(base_dir, filename), "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

html_b64 = get_b64("index.html")
css_b64 = get_b64("styles.css")
js_b64 = get_b64("app.js")
svg_b64 = get_b64("logo.svg")

script = f"""async () => {{
  function b64ToUtf8(str) {{
    const binary = atob(str);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) {{
      bytes[i] = binary.charCodeAt(i);
    }}
    return new TextDecoder('utf-8').decode(bytes);
  }}

  const html = b64ToUtf8("{html_b64}");
  const css = b64ToUtf8("{css_b64}");
  const js = b64ToUtf8("{js_b64}");
  const svg = b64ToUtf8("{svg_b64}");

  const workerCode = `
export default {{
  async fetch(request) {{
    const url = new URL(request.url);
    const path = url.pathname;

    const headers = {{
      'Access-Control-Allow-Origin': '*',
      'X-Content-Type-Options': 'nosniff',
      'Cache-Control': 'public, max-age=300'
    }};

    if (path === '/styles.css') {{
      return new Response(${{JSON.stringify(css)}}, {{
        headers: {{ ...headers, 'Content-Type': 'text/css; charset=utf-8' }}
      }});
    }}

    if (path === '/app.js') {{
      return new Response(${{JSON.stringify(js)}}, {{
        headers: {{ ...headers, 'Content-Type': 'application/javascript; charset=utf-8' }}
      }});
    }}

    if (path === '/logo.svg') {{
      return new Response(${{JSON.stringify(svg)}}, {{
        headers: {{ ...headers, 'Content-Type': 'image/svg+xml; charset=utf-8' }}
      }});
    }}

    return new Response(${{JSON.stringify(html)}}, {{
      headers: {{ ...headers, 'Content-Type': 'text/html; charset=utf-8' }}
    }});
  }}
}};
`;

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

with open(os.path.join(base_dir, "deploy_code.js"), "w", encoding="utf-8") as f:
    f.write(script)

print("Deploy code regenerated! Size:", len(script))
