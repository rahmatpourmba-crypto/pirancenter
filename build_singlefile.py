#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import base64

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

with open(os.path.join(base_dir, "index.html"), "r", encoding="utf-8") as f:
    html = f.read()

with open(os.path.join(base_dir, "styles.css"), "r", encoding="utf-8") as f:
    css = f.read()

with open(os.path.join(base_dir, "app.js"), "r", encoding="utf-8") as f:
    js = f.read()

# Replace css and js
html = html.replace('<link rel="stylesheet" href="styles.css">', f'<style>\n{css}\n</style>')
html = html.replace('<script src="app.js"></script>', f'<script>\n{js}\n</script>')

# Replace logo with 3D ruby logo data URI
with open(os.path.join(base_dir, "nav_logo_256.jpg"), "rb") as f:
    nav_b64 = base64.b64encode(f.read()).decode("utf-8")
logo_uri = f"data:image/jpeg;base64,{nav_b64}"

html = html.replace('src="logo.svg"', f'src="{logo_uri}"')
html = html.replace('href="logo.svg"', f'href="{logo_uri}"')

with open(os.path.join(base_dir, "index_bundled.html"), "w", encoding="utf-8") as f:
    f.write(html)

print("index_bundled.html created! Size:", len(html), "bytes")
