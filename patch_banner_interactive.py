import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch index.html
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

old_wrap = """    <div class="hero-banner-wrap">
      <img src="/header_banner.jpg?v=3" alt="پیرانشهر سنتر - بزرگترین بازار آنلاین خرید، فروش و خدمات پیرانشهر" class="hero-banner-img">
    </div>"""

new_wrap = """    <div class="hero-banner-wrap">
      <img src="/header_banner.jpg?v=4" alt="پیرانشهر سنتر - بزرگترین بازار آنلاین خرید، فروش و خدمات پیرانشهر" class="hero-banner-img">
      <button type="button" class="banner-hotspot-add" onclick="openModal('addModal')" aria-label="ثبت آگهی رایگان" title="ثبت آگهی رایگان"></button>
      <button type="button" class="banner-btn-share" onclick="sharePiranCenter()" title="اشتراک‌گذاری و معرفی پیران‌سنتر به دوستان">
        <i class="fas fa-share-alt"></i>
        <span>معرفی و اشتراک اپ</span>
      </button>
    </div>"""

if old_wrap in html:
    html = html.replace(old_wrap, new_wrap, 1)
elif old_wrap.replace('\n', '\r\n') in html:
    html = html.replace(old_wrap.replace('\n', '\r\n'), new_wrap.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_wrap not found in index.html")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Patched index.html successfully!")

# 2. Patch styles.css
css_path = os.path.join(base, 'styles.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css = f.read()

banner_btns_css = """

/* Interactive Banner Buttons (Share App + Add Listing Hotspot) */
.banner-hotspot-add {
  position: absolute;
  left: 47.4%;
  top: 69.5%;
  width: 15%;
  height: 12.6%;
  z-index: 4;
  background: transparent;
  border: none;
  border-radius: 999px;
  cursor: pointer;
  transition: box-shadow 0.2s ease;
}

.banner-hotspot-add:hover {
  box-shadow: 0 0 18px rgba(245, 158, 11, 0.75);
}

.banner-btn-share {
  position: absolute;
  left: 32.4%;
  top: 69.5%;
  width: 14.6%;
  height: 12.6%;
  z-index: 4;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 0 4px;
  border-radius: 999px;
  border: 1px solid rgba(52, 211, 153, 0.85);
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
  color: #FFFFFF;
  font-family: 'Vazirmatn', sans-serif;
  font-size: clamp(6.5px, 1.25vw, 13px);
  font-weight: 800;
  white-space: nowrap;
  cursor: pointer;
  box-shadow: 0 4px 14px rgba(5, 150, 105, 0.45);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.banner-btn-share:hover {
  transform: scale(1.04);
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.7);
}
"""

if '.banner-btn-share' not in css:
    css = css + banner_btns_css.replace('\n', '\r\n')
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(css)
    print("Patched styles.css successfully!")

# 3. Patch app.js with sharePiranCenter()
app_path = os.path.join(base, 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

share_js = """

// Share & Introduce PiranCenter App
window.sharePiranCenter = async function() {
  const shareUrl = 'https://pirancenter.shahramsade87.workers.dev';
  const shareTitle = 'پیران‌سنتر | بازار آنلاین پیرانشهر و مرز تمرچین';
  const shareText = '🌟 پیران‌سنتر | بزرگترین بازار آنلاین خرید، فروش، املاک، خودرو، استوک، طلا، پارچه و خدمات پیرانشهر\\n\\nهمین الان رایگان آگهی ثبت کن یا فایل‌های شهر رو ببین:\\n' + shareUrl + '\\n\\n📢 کانال تلگرام: https://t.me/piran_cinter';

  if (navigator.share) {
    try {
      await navigator.share({ title: shareTitle, text: shareText, url: shareUrl });
      return;
    } catch (err) {
      if (err.name === 'AbortError') return;
    }
  }
  try {
    await navigator.clipboard.writeText(shareText);
    alert('✅ لینک و متن معرفی پیران‌سنتر کپی شد!\\n\\nحالا می‌توانید به راحتی در واتس‌اپ، تلگرام یا پیامک برای دوستان و گروه‌های پیرانشهر ارسال کنید:\\n' + shareUrl);
  } catch (e) {
    prompt('لینک معرفی پیران‌سنتر را کپی و منتشر کنید:', shareUrl);
  }
};
"""

if 'sharePiranCenter' not in js:
    js = js + share_js.replace('\n', '\r\n')
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(js)
    print("Patched app.js successfully!")
