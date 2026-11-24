import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch index.html
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

target_html = '  <!-- Hero Section -->\n  <section class="hero-section">'
if target_html not in html:
    target_html = '  <!-- Hero Section -->\r\n  <section class="hero-section">'

banner_html = '''  <!-- Hero Section -->
  <section class="hero-section">
    <div class="hero-banner-wrap">
      <img src="/header_banner.jpg" alt="پیرانشهر سنتر - بزرگترین بازار آنلاین خرید، فروش و خدمات پیرانشهر" class="hero-banner-img">
    </div>'''

assert target_html in html, "target_html not found in index.html"
if 'hero-banner-wrap' not in html:
    html = html.replace(target_html, banner_html, 1)
    with open(index_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print("Patched index.html successfully.")
else:
    print("index.html already has hero-banner-wrap.")

# 2. Patch styles.css
css_path = os.path.join(base, 'styles.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

target_css = '/* Hero Section */\n.hero-section {'
if target_css not in css:
    target_css = '/* Hero Section */\r\n.hero-section {'

banner_css = '''/* Hero Section */
.hero-banner-wrap {
  max-width: 1080px;
  margin: 0 auto 20px;
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.16);
  border: 1px solid rgba(166, 38, 38, 0.2);
  background: #0F172A;
}

.hero-banner-img {
  width: 100%;
  height: auto;
  display: block;
  object-fit: cover;
}

@media (max-width: 768px) {
  .hero-banner-wrap {
    border-radius: 12px;
    margin-bottom: 14px;
  }
}

.hero-section {'''

assert target_css in css, "target_css not found in styles.css"
if '.hero-banner-wrap' not in css:
    css = css.replace(target_css, banner_css, 1)
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Patched styles.css successfully.")
else:
    print("styles.css already has .hero-banner-wrap.")
