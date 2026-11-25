import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Patch index.html
index_path = os.path.join(base, 'index.html')
with open(index_path, 'r', encoding='utf-8') as f:
    html = f.read()

html = html.replace(
    '<title>پیران سنتر | بازار هوشمند معاملات و نیازمندی‌های پیرانشهر</title>',
    '<title>پیران‌سنتر | ویترین همیشه بازِ بازار پیرانشهر</title>'
).replace(
    '<span>سامانه هوشمند معاملات و نیازمندی‌های پیرانشهر</span>',
    '<span>ویترین همیشه بازِ بازار پیرانشهر</span>'
).replace(
    '<span>سامانه جامع معاملات و نیازمندی‌های پیرانشهر و مرز تمرچین</span>',
    '<span>پیران‌سنتر؛ ویترین همیشه بازِ بازار پیرانشهر</span>'
)

with open(index_path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Patched index.html with slogan!")

# 2. Patch app.js
app_path = os.path.join(base, 'app.js')
with open(app_path, 'r', encoding='utf-8') as f:
    js = f.read()

js = js.replace(
    "const shareTitle = 'پیران‌سنتر | بازار آنلاین پیرانشهر و مرز تمرچین';",
    "const shareTitle = 'پیران‌سنتر؛ ویترین همیشه بازِ بازار پیرانشهر';"
).replace(
    "const shareText = '🌟 پیران‌سنتر | بزرگترین بازار آنلاین خرید، فروش، املاک، خودرو، استوک، طلا، پارچه و خدمات پیرانشهر",
    "const shareText = '🌟 پیران‌سنتر؛ ویترین همیشه بازِ بازار پیرانشهر\\\\nبزرگترین بازار آنلاین خرید، فروش، املاک، خودرو، استوک، طلا، پارچه و خدمات پیرانشهر و مرز تمرچین"
)

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(js)
print("Patched app.js with slogan!")

# 3. Patch worker_d1_full.js manifest.json
worker_path = os.path.join(base, 'worker_d1_full.js')
with open(worker_path, 'r', encoding='utf-8') as f:
    w = f.read()

w = w.replace(
    'name: "پیران سنتر | بازار هوشمند نیازمندی‌ها و مرز تمرچین",',
    'name: "پیران‌سنتر | ویترین همیشه بازِ بازار پیرانشهر",'
)

with open(worker_path, 'w', encoding='utf-8') as f:
    f.write(w)
print("Patched worker_d1_full.js manifest with slogan!")
