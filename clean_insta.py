# -*- coding: utf-8 -*-
with open(r'C:\Users\Admin\Desktop\PiranCenter\app.js', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('source: "پیج اینستاگرام پیران‌ملک",', 'source: "مشاور املاک پیران‌ملک",')
text = text.replace('source: "پیج اینستاگرام خودرو پیرانشهر",', 'source: "نمایشگاه تخصصی خودرو پیرانشهر",')
text = text.replace('تویوتا هایلوکس ۲۰۲۱ شش سیلندر سفارش عمان (جدید از اینستاگرام)', 'تویوتا هایلوکس ۲۰۲۱ شش سیلندر سفارش عمان (فول آپشن)')
text = text.replace('source: "پیج اینستاگرام ماشین پیرانشهر (همین الان)",', 'source: "نمایشگاه مرکزی خودرو پیرانشهر",')

with open(r'C:\Users\Admin\Desktop\PiranCenter\app.js', 'w', encoding='utf-8') as f:
    f.write(text)

print('Cleaned remaining mentions! Mentions of اینستاگرام in app.js:', text.count('اینستاگرام'))
