import os

base = r'C:\Users\Admin\Desktop\PiranCenter'

for fname in ['index.html', 'app.js']:
    fpath = os.path.join(base, fname)
    with open(fpath, 'r', encoding='utf-8') as f:
        s = f.read()
    s = s.replace('فایل‌های برگزیده املاک پیرانشهر', 'آگهی‌های پیران‌سنتر')
    s = s.replace('فایل‌های اختصاصی نمایشگاه خودرو پیرانشهر', 'آگهی‌های خودرو پیران‌سنتر')
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(s)
    print(f"Updated {fname}: contains 'فایل‌های برگزیده'? {'فایل‌های برگزیده' in s}")
