#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re

base_dir = r"C:\Users\Admin\Desktop\PiranCenter"

with open(os.path.join(base_dir, "index.html"), "r", encoding="utf-8") as f:
    html = f.read()

with open(os.path.join(base_dir, "styles.css"), "r", encoding="utf-8") as f:
    css = f.read()

with open(os.path.join(base_dir, "app.js"), "r", encoding="utf-8") as f:
    js = f.read()

with open(os.path.join(base_dir, "logo.svg"), "r", encoding="utf-8") as f:
    svg = f.read()

# Replace <link rel="stylesheet" href="styles.css"> with <style>...</style>
html = html.replace('<link rel="stylesheet" href="styles.css">', f'<style>\n{css}\n</style>')

# Replace <script src="app.js"></script> with <script>...</script>
html = html.replace('<script src="app.js"></script>', f'<script>\n{js}\n</script>')

# Replace <img src="logo.svg" ...> with inline SVG or data URI
import urllib.parse
svg_encoded = urllib.parse.quote(svg)
html = html.replace('src="logo.svg"', f'src="data:image/svg+xml;utf8,{svg_encoded}"')
html = html.replace('href="logo.svg"', f'href="data:image/svg+xml;utf8,{svg_encoded}"')

with open(os.path.join(base_dir, "index_bundled.html"), "w", encoding="utf-8") as f:
    f.write(html)

print("index_bundled.html created! Size:", len(html), "bytes")
