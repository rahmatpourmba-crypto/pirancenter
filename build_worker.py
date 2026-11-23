#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import base64
import os

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

with open(os.path.join(base_dir, "index.html"), "r", encoding="utf-8") as f:
    html_content = f.read()

with open(os.path.join(base_dir, "styles.css"), "r", encoding="utf-8") as f:
    css_content = f.read()

with open(os.path.join(base_dir, "app.js"), "r", encoding="utf-8") as f:
    js_content = f.read()

with open(os.path.join(base_dir, "logo.svg"), "r", encoding="utf-8") as f:
    svg_content = f.read()

# Build worker.js
worker_code = f"""
export default {{
  async fetch(request, env) {{
    const url = new URL(request.url);
    const path = url.pathname;

    const securityHeaders = {{
      'Access-Control-Allow-Origin': '*',
      'X-Content-Type-Options': 'nosniff',
      'Cache-Control': 'public, max-age=3600'
    }};

    if (path === '/styles.css') {{
      return new Response({json.dumps(css_content)}, {{
        headers: {{ ...securityHeaders, 'Content-Type': 'text/css; charset=utf-8' }}
      }});
    }}

    if (path === '/app.js') {{
      return new Response({json.dumps(js_content)}, {{
        headers: {{ ...securityHeaders, 'Content-Type': 'application/javascript; charset=utf-8' }}
      }});
    }}

    if (path === '/logo.svg') {{
      return new Response({json.dumps(svg_content)}, {{
        headers: {{ ...securityHeaders, 'Content-Type': 'image/svg+xml; charset=utf-8' }}
      }});
    }}

    // Default: serve index.html
    return new Response({json.dumps(html_content)}, {{
      headers: {{ ...securityHeaders, 'Content-Type': 'text/html; charset=utf-8' }}
    }});
  }}
}};
"""

with open(os.path.join(base_dir, "worker.js"), "w", encoding="utf-8") as f:
    f.write(worker_code)

print("worker.js successfully built! Size:", len(worker_code), "bytes")
