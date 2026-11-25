import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch index.html
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

old_hero = """    <h2 id="heroTitle" class="hero-headline">
      بزرگترین پایگاه <span class="highlight-gradient">معاملات و نیازمندی‌های</span> پیرانشهر
    </h2>
    <p id="heroSub" class="hero-subtitle">
      مرجع معتبر خرید، فروش، رهن و اجاره، خدمات، استوک و معاملات مرزی شهرستان پیرانشهر
    </p>"""

new_hero = """    <h2 id="heroTitle" class="hero-headline">
      بازار بزرگ <span class="highlight-gradient">کالا، خدمات و مشاغل</span> پیرانشهر
    </h2>
    <p id="heroSub" class="hero-subtitle">
      خرید و فروش بی‌واسطه، معاوضه، معرفی اصناف و خدمات‌رسانی سریع در پیرانشهر، تمرچین و روستاهای تابعه
    </p>"""

old_crlf = old_hero.replace('\n', '\r\n')
if old_hero in html:
    html = html.replace(old_hero, new_hero, 1)
elif old_crlf in html:
    html = html.replace(old_crlf, new_hero.replace('\n', '\r\n'), 1)
else:
    raise RuntimeError("old_hero not found in index.html!")

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Patched index.html hero copy!")

# 2. Patch app.js TRANSLATIONS.fa
app_path = os.path.join(base, 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

js = js.replace(
    'heroTitle: "هوشمندترین بازار املاک و خودرو پیرانشهر",',
    'heroTitle: "بازار بزرگ کالا، خدمات و مشاغل پیرانشهر",'
).replace(
    'heroSub: "تضمین اصالت قیمت با هوش مصنوعی و دریافت خودکار فایل‌ها از تلگرام، اینستاگرام و دیوار در تمام محلات پیرانشهر",',
    'heroSub: "خرید و فروش بی‌واسطه، معاوضه، معرفی اصناف و خدمات‌رسانی سریع در پیرانشهر، تمرچین و روستاهای تابعه",'
)

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(js)
print("Patched app.js hero copy!")
