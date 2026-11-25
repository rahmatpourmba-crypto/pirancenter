import re

# 1. Patch app.js
app_path = r'C:\Users\Admin\Desktop\PiranCenter\app.js'
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

# Mask all hardcoded sample phones and whatsapp in PIRAN_DATA
js = re.sub(r'phone:\s*"0914\d+"', 'phone: "0914......."', js)
js = re.sub(r'whatsapp:\s*"98914\d+"', 'whatsapp: ""', js)

# Replace old sample sources in PIRAN_DATA
old_sources = [
    'کانال تلگرام املاک پیرانشهر',
    'پیج اینستاگرام پیران‌ملک',
    'املاک بازرگانان پیرانشهر',
    'دیوار پیرانشهر',
    'کانال تلگرام نیازمندی‌های پیرانشهر',
    'مشاور املاک امین پیرانشهر',
    'کانال ماشین‌داران پیرانشهر',
    'پیج اینستاگرام خودرو پیرانشهر',
    'کانال تلگرام خودرو غرب',
    'نمایشگاه اتحاد پیرانشهر',
]
for src in old_sources:
    js = js.replace(f'source: "{src}"', 'source: "نمونه و مثال (جهت راهنمایی و آموزش)"')

# Update renderListings() card template
old_map = """  grid.innerHTML = filtered.map(item => {
    return `
      <div class="listing-card card-3d">
        <div class="card-img-wrap">
          <img src="${item.image}" alt="${item.title}" class="card-img" loading="lazy">
          ${item.urgent ? `<span class="badge-urgent"><i class="fas fa-fire"></i> فروش فوری</span>` : ''} ${item.trade ? `<span class="badge-trade"><i class="fas fa-sync-alt"></i> معاوضه</span>` : ''}
          <span class="badge-source"><i class="fab fa-telegram-plane"></i> ${item.source}</span>
          
        </div>"""

new_map = """  grid.innerHTML = filtered.map(item => {
    const isSample = Boolean(item.isSample || (item.phone && item.phone.includes('...')) || (item.source && item.source.includes('نمونه')));
    return `
      <div class="listing-card card-3d">
        <div class="card-img-wrap">
          <img src="${item.image}" alt="${item.title}" class="card-img" loading="lazy">
          ${item.urgent ? `<span class="badge-urgent"><i class="fas fa-fire"></i> فروش فوری</span>` : ''} ${item.trade ? `<span class="badge-trade"><i class="fas fa-sync-alt"></i> معاوضه</span>` : ''}
          <span class="badge-source"><i class="fab fa-telegram-plane"></i> ${item.source}</span>
          ${isSample ? `<span class="badge-sample"><i class="fas fa-info-circle"></i> آگهی نمونه و مثال (جهت راهنمایی)</span>` : ''}
        </div>"""

old_actions = """          <div class="card-actions">
            <a href="tel:${item.phone}" class="btn-call">
              <i class="fas fa-phone-alt"></i> تماس با مالک
            </a>
            <a href="https://wa.me/${item.whatsapp}?text=${encodeURIComponent('سلام، در مورد آگهی ' + item.title + ' در پیران‌سنتر پیام می‌دهم.')}" target="_blank" class="btn-whatsapp">
              <i class="fab fa-whatsapp"></i> واتس‌اپ
            </a>
          </div>"""

new_actions = """          <div class="card-actions">
            ${isSample ? `
              <button type="button" class="btn-call btn-sample-phone" onclick="alert('این آگهی صرفاً نمونه و مثال جهت راهنمایی و آموزش ثبت آگهی است و شماره تماس آن واقعی نمی‌باشد.')">
                <i class="fas fa-phone-slash"></i> 0914....... (نمونه)
              </button>
              <button type="button" class="btn-whatsapp btn-sample-add" onclick="openModal('addModal')">
                <i class="fas fa-plus-circle"></i> ثبت آگهی واقعی
              </button>
            ` : `
              <a href="tel:${item.phone}" class="btn-call">
                <i class="fas fa-phone-alt"></i> تماس با مالک
              </a>
              <a href="https://wa.me/${item.whatsapp}?text=${encodeURIComponent('سلام، در مورد آگهی ' + item.title + ' در پیران‌سنتر پیام می‌دهم.')}" target="_blank" class="btn-whatsapp">
                <i class="fab fa-whatsapp"></i> واتس‌اپ
              </a>
            `}
          </div>"""

for old_s, new_s, label in [(old_map, new_map, 'old_map'), (old_actions, new_actions, 'old_actions')]:
    old_crlf = old_s.replace('\n', '\r\n')
    if old_s in js:
        js = js.replace(old_s, new_s, 1)
    elif old_crlf in js:
        js = js.replace(old_crlf, new_s.replace('\n', '\r\n'), 1)
    else:
        raise RuntimeError(f"{label} not found in app.js!")

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(js)
print("Patched app.js successfully!")

# 2. Patch styles.css
css_path = r'C:\Users\Admin\Desktop\PiranCenter\styles.css'
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

sample_css = """

/* Sample / Training Ad Badge & Masked Phone */
.badge-sample {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background: linear-gradient(135deg, #D97706 0%, #B45309 100%);
  color: #FFFFFF;
  padding: 4px 9px;
  border-radius: 6px;
  font-size: 0.72rem;
  font-weight: 800;
  display: inline-flex;
  align-items: center;
  gap: 5px;
  box-shadow: 0 3px 10px rgba(180, 83, 9, 0.45);
}

.btn-sample-phone {
  background: #F3F4F6 !important;
  color: #4B5563 !important;
  border: 1px dashed #9CA3AF !important;
  cursor: pointer;
  direction: ltr;
  font-family: monospace, 'Vazirmatn', sans-serif;
  font-size: 0.8rem !important;
}

.btn-sample-add {
  background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
  color: #FFFFFF !important;
  border: none !important;
  cursor: pointer;
}
"""

if '.badge-sample' not in css:
    css = css + sample_css.replace('\n', '\r\n')
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Patched styles.css successfully!")
