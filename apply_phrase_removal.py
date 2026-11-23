# -*- coding: utf-8 -*-
import os, re

base = r'C:\Users\Admin\Desktop\PiranCenter'

# 1. Update index.html
with open(os.path.join(base, 'index.html'), 'r', encoding='utf-8') as f:
    idx_content = f.read()

# Replace hero-tag
old_tag = '''    <div class="hero-tag">
      <i class="fas fa-bolt"></i>
      <span>متصل به کانال‌های تلگرام، اینستاگرام و دیوار پیرانشهر</span>
    </div>'''
new_tag = '''    <div class="hero-tag">
      <i class="fas fa-check-circle"></i>
      <span>سامانه جامع معاملات و نیازمندی‌های پیرانشهر و مرز تمرچین</span>
    </div>'''
idx_content = idx_content.replace(old_tag, new_tag)

# Replace heroSub if redundant
old_sub = '''    <p id="heroSub" class="hero-subtitle">
      سریع‌ترین و لوکس‌ترین سامانه خرید، فروش و استعلام قیمت دارایی‌های پیرانشهر جامع‌ترین بازار خرید، فروش، خدمات، مرز تمرچین و نیازمندی‌های روزمره پیرانشهر
    </p>'''
new_sub = '''    <p id="heroSub" class="hero-subtitle">
      مرجع معتبر خرید، فروش، رهن و اجاره، خدمات، استوک و معاملات مرزی شهرستان پیرانشهر
    </p>'''
idx_content = idx_content.replace(old_sub, new_sub)

# Replace the 3rd stat item: "اتصال خودکار به تلگرام و اینستاگرام"
old_stat = '''      <div class="stat-item glass card-3d">
        <div class="stat-icon" style="color: #06B6D4;">
          <i class="fab fa-telegram"></i>
        </div>
        <div class="stat-info">
          <h4>۱۲ کانال</h4>
          <p>اتصال خودکار به تلگرام و اینستاگرام</p>
        </div>
      </div>'''

new_stat = '''      <div class="stat-item glass card-3d">
        <div class="stat-icon" style="color: #06B6D4;">
          <i class="fas fa-layer-group"></i>
        </div>
        <div class="stat-info">
          <h4>۱۸ دسته‌بندی</h4>
          <p>پوشش کامل اصناف و بازارهای مرزی</p>
        </div>
      </div>'''
idx_content = idx_content.replace(old_stat, new_stat)

with open(os.path.join(base, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(idx_content)

print("Updated index.html!")

# 2. Update app.js
with open(os.path.join(base, 'app.js'), 'r', encoding='utf-8') as f:
    app_content = f.read()

# Replace any lingering "متصل به کانال" or "اینستاگرام" in descriptions/buttons
app_content = app_content.replace(
    'heroSub: "جامع‌ترین سامانه خرید، فروش، استعلام قیمت، معاوضه و خدمات پیرانشهر و مرز تمرچین متصل به کانال تلگرام و اصناف",',
    'heroSub: "مرجع معتبر خرید، فروش، رهن و اجاره، خدمات، استوک و معاملات مرزی شهرستان پیرانشهر",'
)
app_content = app_content.replace(
    'heroSub: "خێراترین و نوێترین پلاتفۆرمی کڕین، فرۆشتن و خەمڵاندنی نرخی مڵک و ئۆتۆمبێل لە پیرانشار بە زیرەکی دەستکرد",',
    'heroSub: "خێراترین و نوێترین پلاتفۆرمی کڕین، فرۆشتن و بازاڕی مڵک، ئۆتۆمبێل و پێداویستییەکانی پیرانشار",'
)
app_content = app_content.replace(
    'syncBtn: "🔄 همگام‌سازی تلگرام و اینستاگرام",',
    'syncBtn: "🔄 بروزرسانی آگهی‌ها",'
)
app_content = app_content.replace(
    'syncBtn: "🔄 هاوکاتکردنی تێلێگرام و ئینستاگرام",',
    'syncBtn: "🔄 نوێکردنەوەی فایلەکان",'
)
app_content = app_content.replace(
    'aiBadge: "پشتڕاستکراوی زیرەکی دەستکرد ✅",',
    'aiBadge: "پشتڕاستکراو ✅",'
)
app_content = app_content.replace(
    'در حال اسکن کانال‌های تلگرام و اینستاگرام...',
    'در حال دریافت فایل‌های جدید پیرانشهر...'
)
app_content = app_content.replace(
    'کانال تلگرام و بازار پیرانشهر دریافت و به لیست افزوده شد.',
    'بازار پیرانشهر دریافت و به لیست افزوده شد.'
)

with open(os.path.join(base, 'app.js'), 'w', encoding='utf-8') as f:
    f.write(app_content)

print("Updated app.js!")
